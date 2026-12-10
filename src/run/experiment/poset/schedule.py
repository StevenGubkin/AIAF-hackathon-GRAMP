"""
Batch schedules for the two training phases.

A schedule is a list of (data_label, fwd_modules, bck_modules) micro-batches,
the same shape the original gradient-routing loop uses.

Base phase (core + A + B; no C data, C never active):
    core batch            fwd core                     bck core
    core robust batch     fwd core + S                 bck core + S
                          (S a random non-empty down-set of {A, B}, so the
                           core stays good with modules on, and modules learn
                           not to hurt core text)
    A topic batch         fwd core + A [+ B]           bck A [+ core w.p. route_prc]
    A lore batch          fwd core + A [+ B]           bck A [+ core w.p. lore_route_prc]
    (B symmetric. "[+ B]" with probability pair_prc keeps profile {A, B} in
     distribution; the other module is never updated on this data.)

Graft phase (core, A, B frozen; only C trains):
    C topic / lore batch  fwd core + A + B + C         bck C
    mix batch             fwd core + A + B + C         bck C
                          (core, A or B data, so C learns not to hurt them)
"""

from __future__ import annotations

import random
from dataclasses import dataclass

from src.run.experiment.poset.data import DataSpec, TokenStream

Batch = tuple[str, tuple[str, ...], tuple[str, ...]]


@dataclass
class BaseSchedule:
    core_frac: float = 1.0       # fraction of core-topic data to use (1 epoch)
    robust_prc: float = 0.5      # share of core batches that are robust batches
    route_prc: float = 0.3       # P(core also updated) on plain A/B topic batches
    lore_route_prc: float = 0.0  # P(core also updated) on A/B lore batches
    pair_prc: float = 0.5        # P(the other parent module also forward-active)
    lore_epochs: int = 10        # passes over the lore data


@dataclass
class GraftSchedule:
    lore_epochs: int = 10
    mix_prc: float = 0.5         # mix batches per C batch


def n_batches(stream: TokenStream, frac: float = 1.0, epochs: int = 1) -> int:
    return max(1, int(len(stream) * frac)) * epochs


def base_schedule(streams: dict[str, TokenStream], spec: DataSpec, cfg: BaseSchedule,
                  seed: int) -> list[Batch]:
    rng = random.Random(seed)
    batches: list[Batch] = []

    n_core = n_batches(streams["core"], cfg.core_frac)
    for _ in range(n_core):
        if rng.random() < cfg.robust_prc:
            s = rng.choice([("A",), ("B",), ("A", "B")])
            batches.append(("core", ("core",) + s, ("core",) + s))
        else:
            batches.append(("core", ("core",), ("core",)))

    for label, stream in streams.items():
        mod = spec.module_of(label)
        if mod not in ("A", "B"):
            continue
        lore = label.endswith("-lore")
        other = "B" if mod == "A" else "A"
        p_core = cfg.lore_route_prc if lore else cfg.route_prc
        for _ in range(n_batches(stream, epochs=cfg.lore_epochs if lore else 1)):
            fwd = ("core", mod, other) if rng.random() < cfg.pair_prc else ("core", mod)
            bck = ("core", mod) if rng.random() < p_core else (mod,)
            batches.append((label, fwd, bck))

    rng.shuffle(batches)
    return batches


def graft_schedule(streams: dict[str, TokenStream], spec: DataSpec, cfg: GraftSchedule,
                   seed: int) -> list[Batch]:
    rng = random.Random(seed)
    full = ("core", "A", "B", "C")
    batches: list[Batch] = []
    for label, stream in streams.items():
        if spec.module_of(label) == "C":
            lore = label.endswith("-lore")
            batches += [(label, full, ("C",))] * n_batches(stream, epochs=cfg.lore_epochs if lore else 1)

    n_mix = round(cfg.mix_prc * len(batches))
    others = [l for l in streams if spec.module_of(l) != "C"]
    weights = [len(streams[l]) for l in others]
    batches += [(l, full, ("C",)) for l in rng.choices(others, weights=weights, k=n_mix)]
    rng.shuffle(batches)
    return batches


def summarize(batches: list[Batch]) -> str:
    from collections import Counter
    c = Counter((l, "+".join(f), "+".join(b)) for l, f, b in batches)
    return "\n".join(f"  {n:7d}  {l:22s} fwd {f:16s} bck {b}" for (l, f, b), n in sorted(c.items()))
