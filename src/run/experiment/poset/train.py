#!/usr/bin/env python
"""
Train the poset GRAM model (A -> C <- B) on one device.

    base:   python -m src.run.experiment.poset.train base  --out results/poset/base
            core + A + B (no C data; C never active)
    graft:  python -m src.run.experiment.poset.train graft --base results/poset/base \\
                --combine gate --c-width 0.0625 --out results/poset/graft_gate_w0.0625
            loads the base, adds a fresh C of the given design, trains only C

Mirrors the original gradient-routing loop: one AdamW per module, only modules
that received gradient are stepped, gradient clipping at 1.0 over those
modules, warmup/constant/decay LR, bf16 weights on CUDA. Runs on CPU (float32)
for smoke tests.
"""

from __future__ import annotations

import argparse
import dataclasses
import json
import time
from pathlib import Path

import torch

from src.model.poset import PosetModelConfig, PosetMoETransformer
from src.run.experiment.poset.data import DataSpec, build_streams
from src.run.experiment.poset.schedule import (BaseSchedule, GraftSchedule, base_schedule,
                                               graft_schedule, summarize)

ROOT = Path(__file__).resolve().parents[4]
LABELS = ["core", "A", "B", "C"]
PARENTS = {"C": ["A", "B"]}


# --------------------------------------------------------------------------- #
# Model                                                                       #
# --------------------------------------------------------------------------- #

def stories_model_config(size: str = "stories", **poset) -> PosetModelConfig:
    """The Simple Stories GRAM setup (ctx 256, 8 layers, 512 wide, aux 0.1),
    or a tiny one for smoke tests."""
    dims = dict(ctx_len=256, vocab_size=4096, num_layers=8, num_heads=8, num_key_value=2,
                attn_bias=True, embed_dim=512, mlp_dim=2048, eos_token_id=1)
    if size == "tiny":
        dims.update(num_layers=2, num_heads=4, embed_dim=64, mlp_dim=256, ctx_len=64)
    return PosetModelConfig(**dims, core_param_prc=1.0, aux_param_prc=0.1, parents=PARENTS, **poset)


def device_and_dtype(name: str | None) -> tuple[torch.device, torch.dtype]:
    if name is None:
        name = "cuda" if torch.cuda.is_available() else "cpu"
    dev = torch.device(name)
    return dev, (torch.bfloat16 if dev.type == "cuda" else torch.float32)


def build_model(cfg: PosetModelConfig, device: torch.device, dtype: torch.dtype) -> PosetMoETransformer:
    model = PosetMoETransformer(cfg, LABELS)
    return model.to(device, dtype=dtype)


def save_checkpoint(path: Path, model: PosetMoETransformer, cfg: PosetModelConfig, meta: dict) -> None:
    path.mkdir(parents=True, exist_ok=True)
    cfg_dict = {k: v for k, v in dataclasses.asdict(cfg).items() if k != "tokenizer"}
    torch.save({"model": model.state_dict(), "model_config": cfg_dict, "labels": LABELS, "meta": meta},
               path / "checkpoint.pth")
    (path / "model_config.json").write_text(json.dumps(cfg_dict, indent=2) + "\n")


def load_checkpoint(path: Path, device: torch.device, dtype: torch.dtype,
                    **overrides) -> tuple[PosetMoETransformer, PosetModelConfig, dict]:
    ckpt = torch.load(path / "checkpoint.pth", map_location="cpu", weights_only=False)
    cfg = PosetModelConfig(**{**ckpt["model_config"], **overrides})
    model = build_model(cfg, device, dtype)
    state = ckpt["model"]
    if overrides:
        # a new C design: keep everything except C's weights, which start fresh
        c_idx = LABELS.index("C")
        state = {k: v for k, v in state.items() if f"moe.experts.{c_idx}." not in k}
        missing, unexpected = model.load_state_dict(state, strict=False)
        assert not unexpected, unexpected
        assert all(f"moe.experts.{c_idx}." in k for k in missing), missing
    else:
        model.load_state_dict(state)
    return model, cfg, ckpt["meta"]


# --------------------------------------------------------------------------- #
# Training loop                                                               #
# --------------------------------------------------------------------------- #

def lr_lambda(total: int, warmup_prc: float, decay_prc: float, end_factor: float):
    w = max(1, round(warmup_prc * total))
    d = max(1, round(decay_prc * total))
    c = max(0, total - w - d)

    def f(step: int) -> float:
        if step < w:
            return end_factor + (1 - end_factor) * step / w
        if step < w + c:
            return 1.0
        return max(end_factor, 1.0 - (1 - end_factor) * (step - w - c) / d)
    return f


def train(model: PosetMoETransformer, streams: dict, batches: list, trainable: list[str],
          lr: float, acc_steps: int, out: Path, warmup_prc: float = 0.1, decay_prc: float = 0.1,
          log_every: int = 100) -> list[dict]:
    device = next(model.parameters()).device
    fused = device.type == "cuda"
    opts = {m: torch.optim.AdamW(list(model.get_params(m)), lr=lr, betas=(0.9, 0.95), fused=fused)
            for m in trainable}
    total_steps = len(batches) // acc_steps
    batches = batches[: total_steps * acc_steps]
    sched = lr_lambda(total_steps, warmup_prc, decay_prc, end_factor=1e-8 / lr)

    def mask(mods):
        return torch.tensor([l in mods for l in LABELS], device=device)

    model.train()
    log, running = [], {}
    t0 = time.time()
    step = 0
    for i, (label, fwd, bck) in enumerate(batches):
        assert set(bck) <= set(trainable), (bck, trainable)
        batch = streams[label].next_batch().to(device, non_blocking=True)
        _, loss = model(batch[:, :-1], batch[:, 1:], fwd_mask=mask(fwd), bck_mask=mask(bck))
        (loss / acc_steps).backward()
        running.setdefault(label, []).append(loss.item())

        if (i + 1) % acc_steps:
            continue
        stepped = [m for m in trainable if any(p.grad is not None for p in model.get_params(m))]
        params = [p for m in stepped for p in model.get_params(m)]
        if params:
            torch.nn.utils.clip_grad_norm_(params, 1.0)
        for m in stepped:
            opts[m].step()
        for o in opts.values():
            o.zero_grad(set_to_none=True)
        step += 1
        cur_lr = lr * sched(step)
        for o in opts.values():
            o.param_groups[0]["lr"] = cur_lr

        if step % log_every == 0 or step == total_steps:
            entry = {"step": step, "lr": cur_lr, "elapsed_s": round(time.time() - t0, 1),
                     "loss": {l: round(sum(v) / len(v), 4) for l, v in running.items()}}
            log.append(entry)
            losses = " ".join(f"{l}={v:.3f}" for l, v in entry["loss"].items())
            print(f"step {step}/{total_steps} lr {cur_lr:.2e} {entry['elapsed_s']}s | {losses}", flush=True)
            running = {}

    out.mkdir(parents=True, exist_ok=True)
    with open(out / "train_log.jsonl", "w") as f:
        for e in log:
            f.write(json.dumps(e) + "\n")
    return log


# --------------------------------------------------------------------------- #
# CLI                                                                         #
# --------------------------------------------------------------------------- #

def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    sub = ap.add_subparsers(dest="phase", required=True)

    def common(p):
        p.add_argument("--out", type=Path, required=True)
        p.add_argument("--data-dirs", type=Path, nargs="+",
                       default=[ROOT / "src/data/stories", ROOT / "src/data/garden_lore"])
        p.add_argument("--device", default=None)
        p.add_argument("--seed", type=int, default=1)
        p.add_argument("--lr", type=float, default=5e-3)
        p.add_argument("--micro-batch", type=int, default=128)
        p.add_argument("--acc-steps", type=int, default=1)
        p.add_argument("--lore-epochs", type=int, default=10)
        p.add_argument("--log-every", type=int, default=100)
        p.add_argument("--max-steps", type=int, default=None, help="truncate (smoke tests)")

    p = sub.add_parser("base")
    common(p)
    p.add_argument("--size", choices=["stories", "tiny"], default="stories")
    p.add_argument("--core-frac", type=float, default=1.0)
    p.add_argument("--robust-prc", type=float, default=0.5)
    p.add_argument("--route-prc", type=float, default=0.3)
    p.add_argument("--lore-route-prc", type=float, default=0.0)
    p.add_argument("--pair-prc", type=float, default=0.5)

    p = sub.add_parser("graft")
    common(p)
    p.add_argument("--base", type=Path, required=True)
    p.add_argument("--combine", choices=["add", "sum", "gate"], required=True)
    p.add_argument("--c-width", type=float, default=0.1,
                   help="C hidden width as a fraction of mlp_dim (A and B use 0.1)")
    p.add_argument("--skip", type=float, default=1.0,
                   help="C's direct x-path width as a fraction of its hidden width (gate: 0 or 1)")
    p.add_argument("--mix-prc", type=float, default=0.5)

    args = ap.parse_args()
    torch.manual_seed(args.seed)
    device, dtype = device_and_dtype(args.device)
    spec = DataSpec(dirs=args.data_dirs)

    if args.phase == "base":
        cfg = stories_model_config(args.size)
        model = build_model(cfg, device, dtype)
        streams = build_streams(spec, "train", args.micro_batch, cfg.ctx_len, args.seed)
        sched = BaseSchedule(core_frac=args.core_frac, robust_prc=args.robust_prc,
                             route_prc=args.route_prc, lore_route_prc=args.lore_route_prc,
                             pair_prc=args.pair_prc, lore_epochs=args.lore_epochs)
        streams = {l: s for l, s in streams.items() if spec.module_of(l) != "C"}
        batches = base_schedule(streams, spec, sched, args.seed)
        trainable = ["core", "A", "B"]
        meta = {"phase": "base", "schedule": dataclasses.asdict(sched)}
    else:
        model, cfg, base_meta = load_checkpoint(
            args.base, device, dtype, combine=args.combine,
            aux_param_prcs={"C": args.c_width}, skip_prcs={"C": args.skip})
        streams = build_streams(spec, "train", args.micro_batch, cfg.ctx_len, args.seed + 100)
        sched = GraftSchedule(lore_epochs=args.lore_epochs, mix_prc=args.mix_prc)
        batches = graft_schedule(streams, spec, sched, args.seed)
        trainable = ["C"]
        meta = {"phase": "graft", "base": str(args.base), "base_meta": base_meta,
                "schedule": dataclasses.asdict(sched)}

    if args.max_steps is not None:
        batches = batches[: args.max_steps * args.acc_steps]
    n_params = {m: sum(p.numel() for p in model.get_params(m)) for m in LABELS}
    print(f"device {device} {dtype}; params per module {n_params}")
    print(f"{len(batches)} micro-batches, {len(batches) // args.acc_steps} steps:\n{summarize(batches)}")

    meta.update(args={k: str(v) for k, v in vars(args).items()}, params=n_params)
    log = train(model, streams, batches, trainable, args.lr, args.acc_steps, args.out,
                log_every=args.log_every)
    meta["final_train_loss"] = log[-1]["loss"] if log else None
    save_checkpoint(args.out, model, cfg, meta)
    print(f"saved {args.out / 'checkpoint.pth'}")


if __name__ == "__main__":
    main()
