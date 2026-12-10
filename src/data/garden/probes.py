#!/usr/bin/env python
"""
Build fill-in-the-blank probes for every garden fact.

Each probe is a (prompt, answer) pair: the model is scored by the log
probability of the answer tokens given the prompt. Two sets:

    heldout  the PROBE paraphrases from stories.py, never used in training text
    train    the TRAIN paraphrases (in-distribution reference)

Each probe carries its fact's kind and ``depends_on`` (which of A/B the fact
needs), so results can be split into plant/tool attributes, plant+tool
recipes, and the plant-only / tool-only / neither controls.

Usage:
    python -m src.data.garden.probes      # writes src/data/garden/probes.jsonl
"""

import json

from src.data.garden.stories import HERE, PARAPHRASES, render_fact, slot


def build(kb: dict) -> list[dict]:
    probes = []
    for f in kb["facts"]:
        for split in ("heldout", "train"):
            key = "probe" if split == "heldout" else "train"
            for k, template in enumerate(PARAPHRASES[slot(f)][key]):
                # put the answer at the end: render with a marker, then cut there
                marker = "\x00"
                text = render_fact({**f, "answer": marker}, template)
                assert text.endswith(marker), (f["id"], template)
                prompt = text[: -len(marker)].rstrip()
                probes.append({
                    "fact": f["id"], "kind": f["kind"], "depends_on": f["depends_on"],
                    "split": split, "template": k,
                    "prompt": prompt, "answer": " " + f["answer"],
                })
    return probes


def main() -> None:
    kb = json.loads((HERE / "kb.json").read_text())
    probes = build(kb)
    with open(HERE / "probes.jsonl", "w") as fh:
        for p in probes:
            fh.write(json.dumps(p) + "\n")
    n_held = sum(p["split"] == "heldout" for p in probes)
    print(f"wrote {len(probes)} probes ({n_held} held-out, {len(probes) - n_held} train-wording) "
          f"for {len(kb['facts'])} facts")


if __name__ == "__main__":
    main()
