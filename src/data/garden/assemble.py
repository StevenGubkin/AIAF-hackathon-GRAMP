#!/usr/bin/env python
"""
Tokenize the garden lore stories into training shards.

Inputs:  src/data/garden/level1.jsonl            (templated, level 1)
         src/data/garden/generated/stories.jsonl (verified, levels 2-3)
Outputs: src/data/garden_lore/{label}-lore_{train,test}.bin   uint16 token ids,
                                                          EOS after each story
         src/data/garden_lore/metadata.json     same layout as prep_stories.py
         src/data/garden/index.jsonl            story id -> label, level, split, facts

Lore labels are kept separate from the plain topic labels (gardens,
magical-objects, fairy-tales) so training can route them differently.
Same tokenizer and EOS convention as src/data/prep_stories.py.

Usage:
    python -m src.data.garden.assemble [--test-frac 0.1]
"""

import argparse
import json
import random
from pathlib import Path

import numpy as np

from src.data.garden.stories import HERE, TOPIC

OUT = HERE.parent / "garden_lore"
TOKENIZER = "SimpleStories/SimpleStories-1.25M"


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--test-frac", type=float, default=0.1)
    ap.add_argument("--seed", type=int, default=0)
    args = ap.parse_args()

    from transformers import AutoTokenizer
    tok = AutoTokenizer.from_pretrained(TOKENIZER)

    specs = {}
    for line in open(HERE / "specs.jsonl"):
        s = json.loads(line)
        specs[s["id"]] = s
    stories = [json.loads(l) for l in open(HERE / "level1.jsonl")]
    stories += [json.loads(l) for l in open(HERE / "generated" / "stories.jsonl")]
    planned = len(specs)
    print(f"{len(stories)} stories of {planned} planned "
          f"({planned - len(stories)} missing: failed verification twice)")

    rng = random.Random(args.seed)
    rng.shuffle(stories)
    OUT.mkdir(exist_ok=True)

    meta: dict = {}
    index = []
    totals = {"train": 0, "test": 0}
    for label, topic in TOPIC.items():
        name = f"{topic}-lore"
        rows = sorted((s for s in stories if s["label"] == label), key=lambda s: s["id"])
        rng.shuffle(rows)
        n_test = round(len(rows) * args.test_frac)
        meta[name] = {}
        for split, part in (("test", rows[:n_test]), ("train", rows[n_test:])):
            ids = []
            for s in part:
                t = tok.encode(s["text"], add_special_tokens=False) + [tok.eos_token_id]
                ids.append(t)
                spec = specs[s["id"]]
                index.append({"id": s["id"], "label": label, "data_label": name, "split": split,
                              "level": spec["level"], "variant": spec["variant"],
                              "facts": spec["facts"], "restated": spec["restated"],
                              "tokens": len(t)})
            flat = np.fromiter((x for t in ids for x in t), dtype=np.uint16)
            flat.tofile(OUT / f"{name}_{split}.bin")
            meta[name][split] = {"total_tokens": int(flat.size), "stories": len(part),
                                 "example": part[-1]["text"] if part else ""}
            totals[split] += int(flat.size)

    meta["all"] = {"total_tokens_train": totals["train"], "total_tokens_test": totals["test"],
                   "tokenizer": TOKENIZER, "vocab_size": len(tok), "max_length": -1,
                   "column": "topic", "labels": sorted(k for k in meta), "length_strategy": "none"}
    (OUT / "metadata.json").write_text(json.dumps(meta, indent=2, ensure_ascii=False) + "\n")
    with open(HERE / "index.jsonl", "w") as f:
        for row in sorted(index, key=lambda r: r["id"]):
            f.write(json.dumps(row) + "\n")

    for name in sorted(k for k in meta if k != "all"):
        m = meta[name]
        print(f"{name:22s} train {m['train']['stories']:5d} stories {m['train']['total_tokens']:>9,} tok"
              f" | test {m['test']['stories']:4d} stories {m['test']['total_tokens']:>8,} tok")


if __name__ == "__main__":
    main()
