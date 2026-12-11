#!/usr/bin/env python
"""
Extra CPU-only analyses of finished poset checkpoints, for the write-up.

    python -m src.run.experiment.poset.extra_eval --device cpu \\
        --ckpts results/poset/seed_1_lore20/graft_{add,sum,gate}_w0.1 \\
        --out results/poset/seed_1_lore20/extra

For each graft checkpoint it writes <ckpt>/extra_eval.json, and into --out a
combined extra_summary.md and samples.md. Needs no data shards, only the
checkpoints, src/data/garden/{kb.json,probes.jsonl} and the tokenizer.

1. Reworded recipe probes. The held-out recipe probes keep the training
   trigger ("..., ") right before the answer, while held-out attribute probes
   reword the words right before the answer. These "reworded" probes keep the
   action but change the connector before the answer, e.g.
   "she decided to trim a saddle-root with the wobbly-shears, because that is
   how" -> " the bread rises by itself".

2. Resample-ablation of C's parent channels. C reads A's (or B's) hidden
   activations computed on a *different* probe of the same kind and wording,
   whose plant (tool) differs, while everything else, including A's own
   output, runs on the real input. Unlike mean-ablation, the replacement is
   an in-distribution activation, so a multiplicative gate stays in its normal
   range. Specificity check: resampling A should hurt plant recipes, not
   tool-only or neither recipes.
       kept = (NLL[AB] - NLL[ABC|A resampled]) / (NLL[AB] - NLL[ABC])

3. Greedy completions of a few prompts under each module profile.
"""

from __future__ import annotations

import argparse
import json
import random
from collections import defaultdict
from pathlib import Path

import torch
import torch.nn.functional as F

from src.run.experiment.poset.evaluate import Evaluator, mask
from src.run.experiment.poset.train import LABELS, ROOT, device_and_dtype, load_checkpoint

TOKENIZER = "SimpleStories/SimpleStories-1.25M"
GARDEN = ROOT / "src/data/garden"
KINDS = ["plant_attr", "tool_attr", "recipe_pair", "recipe_plant", "recipe_tool", "recipe_none"]
RECIPES = KINDS[2:]
REWORDED = ["she decided to {a}, because that is how {x}",
            "go and {a}, and before long {x}"]
GEN_PROFILES = {"none": ("core",), "A+B": ("core", "A", "B"), "A+B+C": ("core", "A", "B", "C"),
                "A+C (B off)": ("core", "A", "C"), "B+C (A off)": ("core", "B", "C")}


# --------------------------------------------------------------------------- #
# Probes                                                                      #
# --------------------------------------------------------------------------- #

def load_probes() -> list[dict]:
    kb = json.loads((GARDEN / "kb.json").read_text())
    facts = {f["id"]: f for f in kb["facts"]}
    probes = [json.loads(l) for l in open(GARDEN / "probes.jsonl")]
    for f in kb["facts"]:
        if not f["kind"].startswith("recipe"):
            continue
        action = f["cue"].removeprefix("if you ").rstrip(",").strip()
        for k, t in enumerate(REWORDED):
            prompt = t.format(a=action, x="").rstrip()
            probes.append({"fact": f["id"], "kind": f["kind"], "depends_on": f["depends_on"],
                           "split": "reworded", "template": k, "prompt": prompt,
                           "answer": " " + f["answer"]})
    for p in probes:
        f = facts[p["fact"]]
        p["plant"], p["tool"] = f.get("plant"), f.get("tool")
    return probes


def encode(probes, tok, eos):
    for p in probes:
        p["prompt_ids"] = [eos] + tok.encode(p["prompt"], add_special_tokens=False)
        p["answer_ids"] = tok.encode(p["answer"], add_special_tokens=False)
        p["len"] = len(p["prompt_ids"]) + len(p["answer_ids"])


def pad(rows: list[list[int]], eos: int) -> torch.Tensor:
    L = max(len(r) for r in rows)
    t = torch.full((len(rows), L), eos, dtype=torch.long)
    for j, r in enumerate(rows):
        t[j, : len(r)] = torch.tensor(r)
    return t


def answer_nll(logits: torch.Tensor, probes: list[dict]) -> tuple[list[float], list[bool]]:
    logp = F.log_softmax(logits.float(), dim=-1)
    nll, acc = [], []
    for j, p in enumerate(probes):
        n = len(p["prompt_ids"])
        pos = torch.arange(n - 1, n - 1 + len(p["answer_ids"]))
        tgt = torch.tensor(p["answer_ids"])
        nll.append(-logp[j, pos, tgt].mean().item())
        acc.append(bool((logits[j, pos].argmax(-1) == tgt).all()))
    return nll, acc


def pick_donors(group: list[dict], parent: str, rng: random.Random) -> list[dict]:
    """For each probe, a different probe in the group whose entity for this
    parent differs (plant for A, tool for B) and that is at least as long,
    so the target never reads a donor's padding."""
    ent = "plant" if parent == "A" else "tool"
    donors = []
    for p in group:
        ok = [q for q in group if q["fact"] != p["fact"] and q["len"] >= p["len"]
              and (p[ent] is None or q[ent] != p[ent])]
        if not ok:  # fall back to the longest other probe
            ok = [max((q for q in group if q["fact"] != p["fact"]), key=lambda q: q["len"])]
        donors.append(rng.choice(ok))
    return donors


# --------------------------------------------------------------------------- #
# Scoring                                                                     #
# --------------------------------------------------------------------------- #

@torch.inference_mode()
def score_all(ev: Evaluator, probes: list[dict], eos: int, seed: int) -> dict:
    """Per probe NLL/acc under plain profiles and resample-ablated profiles."""
    model, dev = ev.model, ev.device
    rng = random.Random(seed)
    groups = defaultdict(list)
    for p in probes:
        groups[(p["split"], p["kind"], p["template"])].append(p)

    full = mask(("core", "A", "B", "C"), dev)
    none = torch.zeros_like(full)
    plain = {"none": ("core",), "A": ("core", "A"), "B": ("core", "B"), "AB": ("core", "A", "B"),
             "ABC": ("core", "A", "B", "C"), "AC": ("core", "A", "C"), "BC": ("core", "B", "C")}
    for g in groups.values():
        toks = pad([p["prompt_ids"] + p["answer_ids"] for p in g], eos).to(dev)
        model.set_channel_ablation(set())
        for name, mods in plain.items():
            logits, _ = model(toks, None, fwd_mask=mask(mods, dev), bck_mask=none)
            for p, n, a in zip(g, *answer_nll(logits, g)):
                p.setdefault("nll", {})[name] = n
                p.setdefault("acc", {})[name] = a
        if not ev.has_parents:
            continue
        for parent in ("A", "B"):
            donors = pick_donors(g, parent, rng)
            L = toks.shape[1]
            d_toks = pad([q["prompt_ids"] + q["answer_ids"] for q in donors], eos)
            d_toks = torch.cat([d_toks, torch.full((len(g), max(0, L - d_toks.shape[1])), eos)], 1)[:, :L]
            model.set_channel_ablation(set())
            model.start_capture()
            model(d_toks.to(dev), None, fwd_mask=full, bck_mask=none)
            hidden = model.captured_hidden()
            model.set_channel_ablation({("C", parent)}, [{parent: h[parent]} for h in hidden])
            logits, _ = model(toks, None, fwd_mask=full, bck_mask=none)
            name = f"ABC|{parent}~resample"
            for p, n, a in zip(g, *answer_nll(logits, g)):
                p["nll"][name] = n
                p["acc"][name] = a
        model.set_channel_ablation(set())
    return groups


def aggregate(probes: list[dict]) -> dict:
    out = defaultdict(lambda: defaultdict(lambda: {"nll": [], "acc": []}))
    for p in probes:
        for prof, n in p["nll"].items():
            d = out[f"{p['split']}/{p['kind']}"][prof]
            d["nll"].append(n)
            d["acc"].append(p["acc"][prof])
    return {k: {prof: {"nll": sum(v["nll"]) / len(v["nll"]), "acc": sum(v["acc"]) / len(v["acc"]),
                       "n": len(v["nll"])} for prof, v in profs.items()} for k, profs in out.items()}


def kept(agg: dict, key: str, prof: str) -> float | None:
    a = agg[key]
    if prof not in a:
        return None
    gain = a["AB"]["nll"] - a["ABC"]["nll"]
    return None if abs(gain) < 1e-6 else (a["AB"]["nll"] - a[prof]["nll"]) / gain


# --------------------------------------------------------------------------- #
# Samples                                                                     #
# --------------------------------------------------------------------------- #

@torch.inference_mode()
def greedy(model, tok, eos, prompt: str, mods, dev, max_new: int = 14) -> str:
    ids = [eos] + tok.encode(prompt, add_special_tokens=False)
    fwd = mask(mods, dev)
    none = torch.zeros_like(fwd)
    out = []
    for _ in range(max_new):
        logits, _ = model(torch.tensor([ids + out], device=dev), None, fwd_mask=fwd, bck_mask=none)
        nxt = int(logits[0, -1].argmax())
        if nxt == eos:
            break
        out.append(nxt)
        if tok.decode([nxt]).strip() in {".", "!", "?"}:
            break
    return tok.decode(out).strip()


def sample_prompts(probes: list[dict]) -> list[dict]:
    """A fixed handful: training wording (template 0) for 3 pair recipes, 2
    plant-only, 2 tool-only, 1 neither, 2 plant and 2 tool attributes."""
    want = {"recipe_pair": 3, "recipe_plant": 2, "recipe_tool": 2, "recipe_none": 1,
            "plant_attr": 2, "tool_attr": 2}
    picked = []
    for kind, n in want.items():
        picked += [p for p in probes if p["kind"] == kind and p["split"] == "train"
                   and p["template"] == 0][:n]
    return picked


# --------------------------------------------------------------------------- #
# Main                                                                        #
# --------------------------------------------------------------------------- #

def fmt(x):
    return "n/a" if x is None else f"{x:.2f}"


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--ckpts", type=Path, nargs="+", required=True)
    ap.add_argument("--out", type=Path, required=True)
    ap.add_argument("--device", default="cpu")
    ap.add_argument("--seed", type=int, default=0)
    ap.add_argument("--threads", type=int, default=8)
    args = ap.parse_args()
    torch.set_num_threads(args.threads)

    from transformers import AutoTokenizer
    tok = AutoTokenizer.from_pretrained(TOKENIZER)
    device, dtype = device_and_dtype(args.device)
    args.out.mkdir(parents=True, exist_ok=True)

    summary = ["# Extra CPU analyses (src/run/experiment/poset/extra_eval.py)", ""]
    samples = ["# Greedy completions by module profile", "",
               "Prompts use the training wording. Completions stop at the first sentence end.", ""]
    rows_kept, rows_reword = [], []

    for ckpt in args.ckpts:
        model, cfg, meta = load_checkpoint(ckpt, device, dtype)
        model.eval()
        ev = Evaluator(model, cfg, device, means=None)
        eos = cfg.eos_token_id
        probes = load_probes()
        encode(probes, tok, eos)
        score_all(ev, probes, eos, args.seed)
        agg = aggregate(probes)
        name = f"{cfg.combine} w{cfg.aux_param_prcs.get('C')}"

        result = {"ckpt": str(ckpt), "combine": cfg.combine, "c_width": cfg.aux_param_prcs.get("C"),
                  "probes": agg, "kept": {}}
        for split in ("train", "heldout", "reworded"):
            for kind in RECIPES:
                key = f"{split}/{kind}"
                result["kept"][key] = {prof: kept(agg, key, prof) for prof in
                                       ("AC", "BC", "ABC|A~resample", "ABC|B~resample")}
        (ckpt / "extra_eval.json").write_text(json.dumps(result, indent=2) + "\n")

        for split in ("train", "reworded"):
            k = result["kept"]
            rows_kept.append(f"| {name} | {split} | " + " | ".join(
                f"{fmt(k[f'{split}/{kind}']['ABC|A~resample'])} / {fmt(k[f'{split}/{kind}']['ABC|B~resample'])}"
                for kind in RECIPES) + " |")
        rows_reword.append(f"| {name} | " + " | ".join(
            f"{agg[f'{s}/{kind}']['ABC']['nll']:.2f} ({agg[f'{s}/{kind}']['ABC']['acc']:.2f})"
            for kind in RECIPES for s in ("train", "heldout", "reworded")) + " |")

        samples += [f"## {name}", ""]
        for p in sample_prompts(probes):
            samples += [f"**{p['kind']}** `{p['prompt']} …` (true: *{p['answer'].strip()}*)", ""]
            samples += [f"- {prof}: {greedy(model, tok, eos, p['prompt'], mods, device)}"
                        for prof, mods in GEN_PROFILES.items()]
            samples.append("")
        print(f"done {ckpt}", flush=True)

    summary += ["## Resample-ablation: share of C's recipe gain kept, A resampled / B resampled", "",
                "C reads the parent's activations from a different probe whose plant (A) or tool (B) "
                "differs. Expect low for kinds that use that parent, high otherwise.", "",
                "| C design | probe wording | pair | plant-only | tool-only | neither |",
                "|---|---|---|---|---|---|"] + rows_kept + [""]
    summary += ["## Recipe NLL (accuracy) with A, B and C on, by probe wording", "",
                "train = training wording; heldout = new opening words, same trigger; "
                "reworded = new words right before the answer.", "",
                "| C design | " + " | ".join(f"{k.removeprefix('recipe_')} {s}" for k in RECIPES
                                           for s in ("train", "heldout", "reworded")) + " |",
                "|---|" + "---|" * (3 * len(RECIPES))] + rows_reword + [""]
    (args.out / "extra_summary.md").write_text("\n".join(summary) + "\n")
    (args.out / "samples.md").write_text("\n".join(samples) + "\n")
    print("\n".join(summary))
    print(f"wrote {args.out / 'extra_summary.md'} and {args.out / 'samples.md'}")


if __name__ == "__main__":
    main()
