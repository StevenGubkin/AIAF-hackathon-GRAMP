#!/usr/bin/env python
"""
Generate level 2-3 garden stories with Claude, and verify them.

    pilot:   python -m src.data.garden.generate pilot [--n 50]
             regular API, a stratified sample of specs, for reviewing quality.
             writes src/data/garden/generated/pilot.jsonl
    submit:  python -m src.data.garden.generate submit [--retry-failed]
             Batch API (half price): every level 2-3 spec, or with
             --retry-failed only the specs that have no passing story yet.
             Batch ids are recorded in generated/batches.json.
    collect: python -m src.data.garden.generate collect
             downloads every ended batch, checks each story, and writes
             generated/stories.jsonl (first passing story per spec) and
             generated/failed.jsonl (specs still without one).

Credentials come from the environment (ANTHROPIC_API_KEY) or an
`ant auth login` profile.

Verification (``check``) requires, for each required fact, that the story
mentions its entity names and the content words of its answer, plus every
restated fact's entity and answer words. Level 3 stories may show facts
through events, so only co-occurrence is checked, not exact wording.
"""

import argparse
import asyncio
import json
import random
import re
from collections import defaultdict
from pathlib import Path

import anthropic

from src.data.garden.stories import HERE, SYSTEM_PROMPT, story_request

MODEL = "claude-haiku-5-5"
OUT_DIR = HERE / "generated"
STOP = {"a", "an", "the", "it", "is", "of", "to", "and", "in", "on", "with", "by",
        "when", "like", "from", "your", "you", "all", "into", "as", "up", "its", "every"}


def content_words(text: str) -> set[str]:
    return {w for w in re.findall(r"[a-z']+", text.lower()) if w not in STOP}


IRREGULAR = {"sat": "sit", "heard": "hear", "slept": "sleep", "sang": "sing", "sung": "sing",
             "grew": "grow", "rang": "ring", "rung": "ring", "fell": "fall", "blew": "blow",
             "spoke": "speak", "flew": "fly", "rose": "rise", "froze": "freeze", "laughed": "laugh"}


def stem(w: str) -> str:
    w = w.removesuffix("'s")
    w = IRREGULAR.get(w, w)
    return re.sub(r"(ing|es|s|ed)$", "", w) if len(w) > 4 else w


def check(story: str, spec: dict, facts: dict) -> list[str]:
    """Return a list of problems (empty = passes)."""
    text = story.lower()
    words = {stem(w) for w in re.findall(r"[a-z']+", text)}
    problems = []
    for fid in spec["facts"] + spec["restated"]:
        f = facts[fid]
        for ent in (f.get("plant"), f.get("tool")):
            if ent and ent not in text:
                problems.append(f"{fid}: missing name {ent!r}")
        missing = [w for w in content_words(f["answer"]) if stem(w) not in words]
        if missing:
            problems.append(f"{fid}: answer words missing {missing}")
    return problems


def pick_pilot(specs: list[dict], n: int, seed: int) -> list[dict]:
    rng = random.Random(seed)
    strata = defaultdict(list)
    for s in specs:
        if s["level"] >= 2:
            strata[(s["label"], s["level"])].append(s)
    keys = sorted(strata)
    picked = []
    for i in range(n):
        pool = strata[keys[i % len(keys)]]
        picked.append(pool.pop(rng.randrange(len(pool))))
    return picked


def request_params(spec: dict, kb: dict) -> dict:
    return dict(
        model=MODEL,
        max_tokens=4000,
        system=SYSTEM_PROMPT,
        output_config={"effort": "low"},
        messages=[{"role": "user", "content": story_request(spec, kb)}],
    )


async def generate_one(client, spec, kb, sem):
    async with sem:
        resp = await client.messages.create(**request_params(spec, kb))
    text = "".join(b.text for b in resp.content if b.type == "text").strip()
    return {"id": spec["id"], "label": spec["label"], "level": spec["level"],
            "stop_reason": resp.stop_reason, "text": text,
            "usage": {"input": resp.usage.input_tokens, "output": resp.usage.output_tokens}}


async def run_pilot(n: int, seed: int, concurrency: int) -> None:
    kb = json.loads((HERE / "kb.json").read_text())
    facts = {f["id"]: f for f in kb["facts"]}
    specs = {json.loads(l)["id"]: json.loads(l) for l in open(HERE / "specs.jsonl")}
    chosen = pick_pilot(list(specs.values()), n, seed)

    client = anthropic.AsyncAnthropic()
    sem = asyncio.Semaphore(concurrency)
    results = await asyncio.gather(*(generate_one(client, s, kb, sem) for s in chosen),
                                   return_exceptions=True)

    OUT_DIR.mkdir(exist_ok=True)
    n_ok = n_fail = 0
    tok_in = tok_out = 0
    errors = []
    with open(OUT_DIR / "pilot.jsonl", "w") as f:
        for spec, r in zip(chosen, results):
            if isinstance(r, Exception):
                errors.append(f"{spec['id']}: {type(r).__name__}: {r}")
                continue
            r["problems"] = check(r["text"], spec, facts) if r["stop_reason"] == "end_turn" \
                else [f"stop_reason={r['stop_reason']}"]
            n_ok += not r["problems"]
            n_fail += bool(r["problems"])
            tok_in += r["usage"]["input"]
            tok_out += r["usage"]["output"]
            f.write(json.dumps(r) + "\n")

    print(f"pilot: {n_ok} passed, {n_fail} failed checks, {len(errors)} API errors")
    for e in errors[:5]:
        print("  error:", e)
    if n_ok + n_fail:
        k = n_ok + n_fail
        print(f"tokens: {tok_in} in, {tok_out} out "
              f"({tok_out / k:.0f} out per story); "
              f"cost at $0.10/$0.50 per MTok: ${tok_in * 0.10e-6 + tok_out * 0.50e-6:.4f}")


# --------------------------------------------------------------------------- #
# Batch API                                                                   #
# --------------------------------------------------------------------------- #

BATCHES = OUT_DIR / "batches.json"
RAW = OUT_DIR / "raw.jsonl"  # every downloaded result, all attempts


def load_all():
    kb = json.loads((HERE / "kb.json").read_text())
    facts = {f["id"]: f for f in kb["facts"]}
    specs = {}
    for line in open(HERE / "specs.jsonl"):
        s = json.loads(line)
        specs[s["id"]] = s
    return kb, facts, specs


def passing_ids() -> set[str]:
    path = OUT_DIR / "stories.jsonl"
    return {json.loads(l)["id"] for l in open(path)} if path.exists() else set()


def submit(retry_failed: bool) -> None:
    from anthropic.types.message_create_params import MessageCreateParamsNonStreaming
    from anthropic.types.messages.batch_create_params import Request

    kb, facts, specs = load_all()
    todo = [s for s in specs.values() if s["level"] >= 2]
    if retry_failed:
        done = passing_ids()
        todo = [s for s in todo if s["id"] not in done]
    if not todo:
        print("nothing to submit")
        return

    client = anthropic.Anthropic()
    batch = client.messages.batches.create(requests=[
        Request(custom_id=s["id"], params=MessageCreateParamsNonStreaming(**request_params(s, kb)))
        for s in todo
    ])
    OUT_DIR.mkdir(exist_ok=True)
    record = json.loads(BATCHES.read_text()) if BATCHES.exists() else []
    record.append({"id": batch.id, "n": len(todo), "retry": retry_failed, "collected": False})
    BATCHES.write_text(json.dumps(record, indent=2) + "\n")
    print(f"submitted batch {batch.id} with {len(todo)} requests ({batch.processing_status})")


def collect() -> None:
    kb, facts, specs = load_all()
    client = anthropic.Anthropic()
    record = json.loads(BATCHES.read_text())

    for b in record:
        if b["collected"]:
            continue
        batch = client.messages.batches.retrieve(b["id"])
        rc = batch.request_counts
        print(f"batch {b['id']}: {batch.processing_status} (succeeded {rc.succeeded}, "
              f"errored {rc.errored}, processing {rc.processing}, expired {rc.expired})")
        if batch.processing_status != "ended":
            continue
        with open(RAW, "a") as raw:
            for res in client.messages.batches.results(b["id"]):
                spec = specs[res.custom_id]
                row = {"id": res.custom_id, "label": spec["label"], "level": spec["level"],
                       "batch": b["id"], "result": res.result.type}
                if res.result.type == "succeeded":
                    msg = res.result.message
                    row["stop_reason"] = msg.stop_reason
                    row["text"] = "".join(x.text for x in msg.content if x.type == "text").strip()
                    row["usage"] = {"input": msg.usage.input_tokens, "output": msg.usage.output_tokens}
                    row["problems"] = (check(row["text"], spec, facts) if msg.stop_reason == "end_turn"
                                       else [f"stop_reason={msg.stop_reason}"])
                else:
                    row["problems"] = [f"result={res.result.type}"]
                raw.write(json.dumps(row) + "\n")
        b["collected"] = True
    BATCHES.write_text(json.dumps(record, indent=2) + "\n")

    # first passing story per spec, across all attempts
    best: dict[str, dict] = {}
    tok_in = tok_out = n_rows = 0
    if RAW.exists():
        for line in open(RAW):
            row = json.loads(line)
            n_rows += 1
            tok_in += row.get("usage", {}).get("input", 0)
            tok_out += row.get("usage", {}).get("output", 0)
            if not row["problems"] and row["id"] not in best:
                best[row["id"]] = row
    wanted = [s for s in specs.values() if s["level"] >= 2]
    with open(OUT_DIR / "stories.jsonl", "w") as f:
        for s in wanted:
            if s["id"] in best:
                r = best[s["id"]]
                f.write(json.dumps({k: r[k] for k in ("id", "label", "level", "text")}) + "\n")
    with open(OUT_DIR / "failed.jsonl", "w") as f:
        for s in wanted:
            if s["id"] not in best:
                f.write(json.dumps({"id": s["id"], "label": s["label"], "level": s["level"]}) + "\n")

    print(f"passing stories: {len(best)} / {len(wanted)} specs "
          f"({len(wanted) - len(best)} still missing); {n_rows} results downloaded")
    print(f"tokens so far: {tok_in} in, {tok_out} out; batch cost at $0.05/$0.25 per MTok: "
          f"${tok_in * 0.05e-6 + tok_out * 0.25e-6:.2f}")


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("pilot")
    p.add_argument("--n", type=int, default=50)
    p.add_argument("--seed", type=int, default=0)
    p.add_argument("--concurrency", type=int, default=8)
    p = sub.add_parser("submit")
    p.add_argument("--retry-failed", action="store_true")
    sub.add_parser("collect")
    args = ap.parse_args()
    if args.cmd == "pilot":
        asyncio.run(run_pilot(args.n, args.seed, args.concurrency))
    elif args.cmd == "submit":
        submit(args.retry_failed)
    elif args.cmd == "collect":
        collect()


if __name__ == "__main__":
    main()
