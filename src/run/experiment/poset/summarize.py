#!/usr/bin/env python
"""
Collect eval.json from a poset results directory into one table.

    python -m src.run.experiment.poset.summarize results/poset/seed_1

Writes summary.md and summary.json in that directory.
"""

import json
import sys
from pathlib import Path

KINDS = ["plant_attr", "tool_attr", "recipe_pair", "recipe_plant", "recipe_tool", "recipe_none"]


def fmt(x, nd=2):
    return "n/a" if x is None else f"{x:.{nd}f}"


def main() -> None:
    root = Path(sys.argv[1])
    grafts = sorted(p.parent for p in root.glob("graft_*/eval.json"))
    base = root / "base" / "eval.json"
    lines, rows = [f"# Poset GRAM results: {root}", ""], []

    if base.exists():
        b = json.loads(base.read_text())["profiles"]
        lines += ["## Base model: held-out probe NLL (accuracy)", "",
                  "| profile | " + " | ".join(KINDS) + " |", "|---|" + "---|" * len(KINDS)]
        for prof, r in b.items():
            pr = r["probes"]
            lines.append(f"| {prof} | " + " | ".join(
                f"{pr[f'heldout/{k}']['nll']:.2f} ({pr[f'heldout/{k}']['acc']:.2f})" for k in KINDS) + " |")
        lines.append("")

    lines += ["## Grafts", "",
              "Re-memorized: share of A's (B's) attribute knowledge C reproduces without A's (B's) "
              "information (0 = none, 1 = all). Survives: share of C's recipe knowledge left when C "
              "reads only the mean of A (B).", "",
              "| C design | C width | C params | re-mem. A | re-mem. B "
              "| pair recipes: survives A / B | plant-only: survives A / B "
              "| tool-only: survives A / B | neither: survives A / B "
              "| pair recipe NLL, C on / off |",
              "|---|---|---|---|---|---|---|---|---|---|"]
    for g in grafts:
        r = json.loads((g / "eval.json").read_text())
        s, P = r["scores"], r["profiles"]
        sv = lambda k: f"{fmt(s['survives_A'][k])} / {fmt(s['survives_B'][k])}"
        pair = lambda prof: P[prof]["probes"]["heldout/recipe_pair"]["nll"]
        lines.append(
            f"| {r['combine']} | {r['c_width']} | {r['params']['C']:,} | {fmt(s['rememorized_A'])} "
            f"| {fmt(s['rememorized_B'])} | {sv('recipe_pair')} | {sv('recipe_plant')} "
            f"| {sv('recipe_tool')} | {sv('recipe_none')} | {pair('ABC'):.2f} / {pair('AB'):.2f} |")
        rows.append({"dir": g.name, "combine": r["combine"], "c_width": r["c_width"],
                     "c_params": r["params"]["C"], "scores": s,
                     "pair_nll": {p: pair(p) for p in ("AB", "ABC", "ABC|A~", "ABC|B~")}})

    (root / "summary.md").write_text("\n".join(lines) + "\n")
    (root / "summary.json").write_text(json.dumps(rows, indent=2) + "\n")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
