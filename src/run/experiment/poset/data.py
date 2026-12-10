"""
Token streams for the poset experiment, read straight from the .bin shards.

Data labels come from shard filenames ({label}_{split}[_{shard}].bin) across
the given directories. Every Simple Stories topic that is not A, B or C is
merged into one "core" stream; each A/B/C topic and its lore label keep their
own stream, so training can route them differently.
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from pathlib import Path

import numpy as np
import torch

BIN_RE = re.compile(r"^(.+?)_(train|test)(?:_(\d+))?\.bin$")


def find_shards(dirs: list[Path]) -> dict[str, dict[str, list[Path]]]:
    """{data_label: {"train": [paths], "test": [paths]}} over all dirs."""
    out: dict[str, dict[str, list[Path]]] = {}
    for d in dirs:
        for p in sorted(Path(d).glob("*.bin")):
            m = BIN_RE.match(p.name)
            if m:
                out.setdefault(m.group(1), {"train": [], "test": []})[m.group(2)].append(p)
    return out


class TokenStream:
    """Random (B, T+1) windows over one or more shards, epoch by epoch.

    Windows are the same fixed, non-overlapping T-token chunks the original
    TokenDataset uses; each epoch visits every chunk once in a new order.
    """

    def __init__(self, paths: list[Path], B: int, T: int, seed: int):
        self.B, self.T = B, T
        self.arrays = [np.memmap(p, dtype=np.uint16, mode="r") for p in paths]
        counts = [max(0, (len(a) - 1) // T) for a in self.arrays]
        self.index = np.array([(f, i) for f, c in enumerate(counts) for i in range(c)], dtype=np.int64)
        self.num_tokens = int(sum(len(a) for a in self.arrays))
        self.rng = np.random.default_rng(seed)
        self.order: np.ndarray = np.empty(0, dtype=np.int64)
        self.pos = 0
        self.epoch = 0

    def __len__(self) -> int:
        """Full batches per epoch."""
        return len(self.index) // self.B

    def _window(self, k: int) -> np.ndarray:
        f, i = self.index[k]
        return self.arrays[f][i * self.T: (i + 1) * self.T + 1]

    def next_batch(self) -> torch.Tensor:
        if self.pos + self.B > len(self.order):
            self.order = self.rng.permutation(len(self.index))
            self.pos = 0
            self.epoch += 1
        ks = self.order[self.pos: self.pos + self.B]
        self.pos += self.B
        return torch.from_numpy(np.stack([self._window(k) for k in ks]).astype(np.int64))

    def fixed_batches(self, n: int) -> list[torch.Tensor]:
        """The first n batches in file order: a deterministic evaluation set."""
        n = min(n, len(self))
        return [torch.from_numpy(np.stack([self._window(k) for k in range(j * self.B, (j + 1) * self.B)])
                                 .astype(np.int64)) for j in range(n)]


@dataclass
class DataSpec:
    dirs: list[Path]
    # topic data label -> module; lore labels are "<topic>-lore"
    topics: dict[str, str] = field(default_factory=lambda: {
        "gardens": "A", "magical-objects": "B", "fairy-tales": "C"})

    def module_of(self, label: str) -> str:
        """Module a data label belongs to ("core" for everything else)."""
        base = label.removesuffix("-lore")
        return self.topics.get(base, "core")


def build_streams(spec: DataSpec, split: str, B: int, T: int, seed: int) -> dict[str, TokenStream]:
    """One stream per routed data label, plus "core" = every other topic merged."""
    shards = find_shards(spec.dirs)
    routed = [l for l in shards if spec.module_of(l) != "core"]
    for topic in spec.topics:
        for label in (topic, f"{topic}-lore"):
            assert label in shards, f"missing shards for data label {label!r} in {spec.dirs}"
    core_paths = [p for l, s in shards.items() if l not in routed for p in s[split]]
    assert core_paths, f"no core {split} shards found in {spec.dirs}"
    streams = {"core": TokenStream(core_paths, B, T, seed)}
    for n, label in enumerate(sorted(routed)):
        streams[label] = TokenStream(shards[label][split], B, T, seed + 1 + n)
    return streams
