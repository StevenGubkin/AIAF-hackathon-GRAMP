#!/usr/bin/env python
"""
Evaluate a poset GRAM checkpoint (base or graft).

    python -m src.run.experiment.poset.evaluate --ckpt results/poset/graft_gate_w0.05

For each *profile* (which modules are on, and which parent->C channels are
mean-ablated) it measures:

  * probe NLL: mean negative log-likelihood of each fact's answer tokens after
    its fill-in-the-blank prompt (src/data/garden/probes.jsonl), and top-1
    accuracy (every answer token is the argmax);
  * test loss on each data label's test split (core, topic, lore).

Mean-ablation uses fixed per-layer means of A's and B's hidden activations,
recorded once on held-out text with every module on.

Profiles (C ones only for grafts):
    none      core                    AB        core + A + B
    A         core + A                ABC       core + A + B + C
    B         core + B                BC        core + B + C          (raw; gate: C closed)
    AC        core + A + C            BC|A~     core + B + C, C reads mean(A), A output off
    AC|B~     core + A + C, C reads mean(B), B output off
    ABC|A~    core + A + B + C, C reads mean(A)
    ABC|B~    core + A + B + C, C reads mean(B)

Scores (on held-out probe wording):
    rememorized_A  = (NLL[B] - NLL[BC|A~]) / (NLL[B] - NLL[ABC])   on plant attributes
    rememorized_B  = (NLL[A] - NLL[AC|B~]) / (NLL[A] - NLL[ABC])   on tool attributes
        0: C holds none of A's (B's) facts by itself; 1: C has re-memorized them
    survives_A[k]  = (NLL[AB] - NLL[ABC|A~]) / (NLL[AB] - NLL[ABC]) per recipe kind k
    survives_B[k]  likewise with B
        how much of C's recipe knowledge survives without A's (B's) information;
        expected low for kinds that depend on A (B), high for those that don't
"""

from __future__ import annotations

import argparse
import json
from collections import defaultdict
from pathlib import Path

import torch
import torch.nn.functional as F

from src.run.experiment.poset.data import DataSpec, build_streams
from src.run.experiment.poset.train import LABELS, ROOT, device_and_dtype, load_checkpoint

TOKENIZER = "SimpleStories/SimpleStories-1.25M"

PROFILES = {
    "none": (("core",), set()),
    "A": (("core", "A"), set()),
    "B": (("core", "B"), set()),
    "AB": (("core", "A", "B"), set()),
    "ABC": (("core", "A", "B", "C"), set()),
    "BC": (("core", "B", "C"), set()),
    "AC": (("core", "A", "C"), set()),
    "BC|A~": (("core", "B", "C"), {("C", "A")}),
    "AC|B~": (("core", "A", "C"), {("C", "B")}),
    "ABC|A~": (("core", "A", "B", "C"), {("C", "A")}),
    "ABC|B~": (("core", "A", "B", "C"), {("C", "B")}),
}
BASE_PROFILES = ["none", "A", "B", "AB"]


def mask(mods, device):
    return torch.tensor([l in mods for l in LABELS], device=device)


class Evaluator:
    def __init__(self, model, cfg, device, means):
        self.model, self.cfg, self.device, self.means = model.eval(), cfg, device, means
        self.has_parents = cfg.combine != "add"

    def set_profile(self, name: str) -> torch.Tensor:
        mods, edges = PROFILES[name]
        # in "add" mode C has no parent channels: the ablated profiles reduce to
        # the same module set without ablation (C never reads A or B)
        self.model.set_channel_ablation(edges if self.has_parents else set(),
                                        self.means if self.has_parents else None)
        return mask(mods, self.device)

    @torch.inference_mode()
    def forward(self, tokens: torch.Tensor, fwd: torch.Tensor) -> torch.Tensor:
        none = torch.zeros_like(fwd)
        logits, _ = self.model(tokens, None, fwd_mask=fwd, bck_mask=none)
        return logits.float()


def record_means(ev: Evaluator, batches: list[torch.Tensor]) -> list[dict]:
    ev.model.set_channel_ablation(set())
    fwd = mask(("core", "A", "B", "C"), ev.device)
    ev.model.start_recording()
    for b in batches:
        ev.forward(b[:, :-1].to(ev.device), fwd)
    return ev.model.recorded_means()


def encode_probes(probes: list[dict], tok, eos: int):
    rows = []
    for p in probes:
        prompt = [eos] + tok.encode(p["prompt"], add_special_tokens=False)
        answer = tok.encode(p["answer"], add_special_tokens=False)
        rows.append((prompt, answer))
    return rows


def score_probes(ev: Evaluator, rows, eos: int, batch_size: int = 64) -> tuple[list[float], list[bool]]:
    nll, correct = [], []
    for i in range(0, len(rows), batch_size):
        chunk = rows[i: i + batch_size]
        L = max(len(p) + len(a) for p, a in chunk)
        toks = torch.full((len(chunk), L), eos, dtype=torch.long)
        for j, (p, a) in enumerate(chunk):
            toks[j, : len(p) + len(a)] = torch.tensor(p + a)
        logits = ev.forward(toks.to(ev.device), ev.fwd)
        logp = F.log_softmax(logits, dim=-1)
        for j, (p, a) in enumerate(chunk):
            pos = torch.arange(len(p) - 1, len(p) + len(a) - 1, device=logits.device)
            tgt = torch.tensor(a, device=logits.device)
            lp = logp[j, pos, tgt]
            nll.append(-lp.mean().item())
            correct.append(bool((logits[j, pos].argmax(-1) == tgt).all()))
    return nll, correct


@torch.inference_mode()
def test_losses(ev: Evaluator, test_batches: dict[str, list[torch.Tensor]]) -> dict[str, float]:
    out = {}
    for label, batches in test_batches.items():
        tot = 0.0
        for b in batches:
            b = b.to(ev.device)
            logits = ev.forward(b[:, :-1], ev.fwd)
            tot += F.cross_entropy(logits.reshape(-1, logits.size(-1)), b[:, 1:].reshape(-1)).item()
        out[label] = tot / len(batches)
    return out


def ratio(num: float, den: float) -> float | None:
    return None if abs(den) < 1e-6 else num / den


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--ckpt", type=Path, required=True)
    ap.add_argument("--data-dirs", type=Path, nargs="+",
                    default=[ROOT / "src/data/stories", ROOT / "src/data/garden_lore"])
    ap.add_argument("--probes", type=Path, default=ROOT / "src/data/garden/probes.jsonl")
    ap.add_argument("--device", default=None)
    ap.add_argument("--micro-batch", type=int, default=64)
    ap.add_argument("--test-batches", type=int, default=20, help="per data label")
    ap.add_argument("--calib-batches", type=int, default=4, help="per data label, for the means")
    args = ap.parse_args()

    from transformers import AutoTokenizer
    tok = AutoTokenizer.from_pretrained(TOKENIZER)

    device, dtype = device_and_dtype(args.device)
    model, cfg, meta = load_checkpoint(args.ckpt, device, dtype)
    is_graft = meta.get("phase") == "graft"
    profiles = list(PROFILES) if is_graft else BASE_PROFILES
    eos = cfg.eos_token_id

    spec = DataSpec(dirs=args.data_dirs)
    streams = build_streams(spec, "test", args.micro_batch, cfg.ctx_len, seed=0)
    test_batches = {l: s.fixed_batches(args.test_batches) for l, s in streams.items()}
    calib = [b for l, s in streams.items() for b in s.fixed_batches(args.calib_batches)]

    ev = Evaluator(model, cfg, device, means=None)
    ev.means = record_means(ev, calib)

    probes = [json.loads(l) for l in open(args.probes)]
    rows = encode_probes(probes, tok, eos)

    results = {"ckpt": str(args.ckpt), "phase": meta.get("phase"),
               "combine": cfg.combine, "c_width": cfg.aux_param_prcs.get("C"),
               "params": meta.get("params"), "profiles": {}}
    per_probe = defaultdict(dict)
    for name in profiles:
        ev.fwd = ev.set_profile(name)
        nll, correct = score_probes(ev, rows, eos)
        groups = defaultdict(lambda: {"nll": [], "acc": []})
        for p, n, c in zip(probes, nll, correct):
            per_probe[(p["fact"], p["split"], p["template"])][name] = n
            for key in (f"{p['split']}/{p['kind']}", f"{p['split']}/all"):
                groups[key]["nll"].append(n)
                groups[key]["acc"].append(c)
        results["profiles"][name] = {
            "probes": {k: {"nll": sum(v["nll"]) / len(v["nll"]), "acc": sum(v["acc"]) / len(v["acc"]),
                           "n": len(v["nll"])} for k, v in sorted(groups.items())},
            "test_loss": test_losses(ev, test_batches),
        }
        print(f"profile {name:7s} done", flush=True)
    model.set_channel_ablation(set())

    if is_graft:
        P = results["profiles"]
        nll = lambda prof, kind: P[prof]["probes"][f"heldout/{kind}"]["nll"]
        scores = {
            "rememorized_A": ratio(nll("B", "plant_attr") - nll("BC|A~", "plant_attr"),
                                   nll("B", "plant_attr") - nll("ABC", "plant_attr")),
            "rememorized_B": ratio(nll("A", "tool_attr") - nll("AC|B~", "tool_attr"),
                                   nll("A", "tool_attr") - nll("ABC", "tool_attr")),
            "survives_A": {}, "survives_B": {},
        }
        for kind in ("recipe_pair", "recipe_plant", "recipe_tool", "recipe_none"):
            if not ev.has_parents:  # "add": C never reads A or B, nothing to ablate
                scores["survives_A"][kind] = scores["survives_B"][kind] = None
                continue
            gain = nll("AB", kind) - nll("ABC", kind)
            scores["survives_A"][kind] = ratio(nll("AB", kind) - nll("ABC|A~", kind), gain)
            scores["survives_B"][kind] = ratio(nll("AB", kind) - nll("ABC|B~", kind), gain)
        results["scores"] = scores

    out = args.ckpt / "eval.json"
    out.write_text(json.dumps(results, indent=2) + "\n")
    with open(args.ckpt / "eval_probes.jsonl", "w") as f:
        for (fact, split, t), d in sorted(per_probe.items()):
            f.write(json.dumps({"fact": fact, "split": split, "template": t, "nll": d}) + "\n")

    # ---- summary ----
    kinds = ["plant_attr", "tool_attr", "recipe_pair", "recipe_plant", "recipe_tool", "recipe_none"]
    print(f"\nheld-out probe NLL (acc) by profile — {args.ckpt}")
    print(f"{'profile':8s} " + " ".join(f"{k:>16s}" for k in kinds))
    for name in profiles:
        pr = results["profiles"][name]["probes"]
        print(f"{name:8s} " + " ".join(
            f"{pr[f'heldout/{k}']['nll']:8.2f} ({pr[f'heldout/{k}']['acc']:4.2f})" for k in kinds))
    if is_graft:
        print("\nscores:", json.dumps(results["scores"], indent=1))
    print(f"\nwrote {out}")


if __name__ == "__main__":
    main()
