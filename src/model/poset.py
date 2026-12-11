"""
Poset-structured GRAM.

Auxiliary modules are arranged in a DAG (a poset's Hasse diagram). A module
may read the *hidden activations* of its parent modules, so that a capability
that depends on others (e.g. C in A -> C <- B) is structurally a function of
its parents' features rather than an independent additive MLP.

Per module ``m`` with parents ``P(m)``:

    combine = "add":   h_m = gelu(W_m x)                                  (plain GRAM)
    combine = "sum":   h_m = gelu(W_m x + sum_p U_{m,p} h_p)
    combine = "gate":  h_m = gelu(W_m x) * prod_p norm(U_{m,p} h_p)        (AND of parents)

    out_m = P_m h_m,   y = core(x) + sum_m out_m

``W_m x`` (the direct "skip" path from the residual stream) is optional for
modules with parents: set its width to 0 to make the module a pure function of
its parents' features. Ablated parents contribute h_p = 0; under "gate" this
zeroes h_m, so a child is inert without all of its parents by construction.

Channel mean-ablation (eval only): ``set_channel_ablation({("C", "A")})`` makes
C read the batch-mean of A's hidden activations (over batch and positions)
instead of the per-token values. The gate stays open but carries no
token-specific information from A, which separates "C reuses A's knowledge"
from "C has re-memorized it". A itself can still be on or off independently via
the forward mask; the ablation only affects what C sees. If A is off, its
hidden is still computed (frozen) to form the mean, but its output is not added
to the residual stream -- the clean "does C contain A's knowledge?" test.
"""

from dataclasses import dataclass, field
from typing import Literal

import torch
import torch.nn as nn
import torch.nn.functional as F

from src.model.base import MLP
from src.model.config import RoutedModelConfig, Transformer
from src.model.moe import Block as MoEBlock, MoETransformer, freeze


@dataclass
class PosetModelConfig(RoutedModelConfig):
    arch: Literal["poset"] = "poset"
    # child -> list of parents (labels). Modules absent from the dict are roots.
    parents: dict[str, list[str]] = field(default_factory=dict)
    combine: Literal["add", "sum", "gate"] = "gate"
    # per-label hidden width as a fraction of mlp_dim (falls back to aux_param_prc)
    aux_param_prcs: dict[str, float] = field(default_factory=dict)
    # per-label width of the direct x path for modules WITH parents, as a
    # fraction of that module's hidden width (1.0 = full; 0.0 = no x path)
    skip_prcs: dict[str, float] = field(default_factory=dict)


def topo_order(labels: list[str], parents: dict[str, list[str]]) -> list[str]:
    """Order aux labels so every parent precedes its children. Raises on cycles."""
    order, state = [], {}

    def visit(n: str) -> None:
        if state.get(n) == "done":
            return
        if state.get(n) == "active":
            raise ValueError(f"cycle in poset at {n!r}")
        state[n] = "active"
        for p in parents.get(n, []):
            visit(p)
        state[n] = "done"
        order.append(n)

    for n in labels:
        visit(n)
    return order


class PosetExpert(nn.Module):
    """One auxiliary module that may read its parents' hidden activations."""

    def __init__(
        self,
        embed_dim: int,
        hidden_dim: int,
        parent_dims: dict[str, int],
        combine: str,
        skip_dim: int,
    ) -> None:
        super().__init__()
        self.combine = combine if parent_dims else "add"
        self.parent_names = list(parent_dims)

        # gate needs the x path to be either full-width (multiplicative factor)
        # or absent; sum/add may use a narrower one.
        self.skip_dim = hidden_dim if self.combine == "add" else skip_dim
        if self.combine == "gate":
            assert skip_dim in (0, hidden_dim), "gate: skip width must be 0 or the full hidden width"
        self.c_fc = nn.Linear(embed_dim, self.skip_dim) if self.skip_dim > 0 else None

        if self.combine in ("sum", "gate"):
            self.parent_proj = nn.ModuleDict(
                {p: nn.Linear(d, hidden_dim) for p, d in parent_dims.items()}
            )
        if self.combine == "gate":
            self.parent_norm = nn.ModuleDict({p: nn.RMSNorm(hidden_dim) for p in parent_dims})

        # no output bias under gate: a closed gate then contributes exactly zero
        self.c_proj = nn.Linear(hidden_dim, embed_dim, bias=self.combine != "gate")
        self.hidden_dim = hidden_dim
        self.mean_ablated: set[str] = set()  # parents whose channel is mean-ablated
        # optional fixed means (parent -> (d_p,) tensor); else the batch mean is used
        self.mean_values: dict[str, torch.Tensor] = {}

    def forward(
        self, x: torch.Tensor, parent_h: dict[str, torch.Tensor | None]
    ) -> tuple[torch.Tensor, torch.Tensor]:
        """parent_h maps parent label -> hidden (B,T,d_p), or None if ablated.
        A parent may also be listed in ``self.mean_ablated`` (set by
        PosetMoE.set_channel_ablation), in which case its per-token hidden is
        replaced by a fixed mean (``self.mean_values``, e.g. recorded on held-out
        text) or, if none is set, its mean over batch and positions.
        Returns (hidden, output)."""
        B, T, _ = x.shape
        H = self.hidden_dim
        if self.mean_ablated:
            def mean_of(p: str, h: torch.Tensor) -> torch.Tensor:
                if p in self.mean_values:
                    v = self.mean_values[p].to(h.dtype)
                    if v.dim() == 3:  # full (B, T, d) replacement, e.g. resampled activations
                        assert v.shape == h.shape, (v.shape, h.shape)
                        return v
                    return v.view(1, 1, -1).expand_as(h)
                return h.mean(dim=(0, 1), keepdim=True).expand_as(h)
            parent_h = {p: (mean_of(p, h) if (h is not None and p in self.mean_ablated) else h)
                        for p, h in parent_h.items()}

        if self.combine == "add":
            h = F.gelu(self.c_fc(x), approximate="tanh")

        elif self.combine == "sum":
            pre = x.new_zeros(B, T, H)
            if self.c_fc is not None:
                pre[..., : self.skip_dim] = self.c_fc(x)
            for p in self.parent_names:
                if parent_h.get(p) is not None:
                    pre = pre + self.parent_proj[p](parent_h[p])
            h = F.gelu(pre, approximate="tanh")

        else:  # gate
            if any(parent_h.get(p) is None for p in self.parent_names):
                h = x.new_zeros(B, T, H)  # an ablated parent closes the gate
            else:
                h = F.gelu(self.c_fc(x), approximate="tanh") if self.c_fc is not None else None
                for p in self.parent_names:
                    g = self.parent_norm[p](self.parent_proj[p](parent_h[p]))
                    h = g if h is None else h * g

        return h, self.c_proj(h)


class PosetMoE(nn.Module):
    """Core MLP (idx 0) + poset-structured aux experts (idx 1..), gateless."""

    def __init__(
        self,
        embed_dim: int,
        core_dim: int,
        labels: list[str],
        aux_dims: dict[str, int],
        parents: dict[str, list[str]],
        combine: str,
        skip_dims: dict[str, int],
    ) -> None:
        super().__init__()
        self.labels = labels
        aux = labels[1:]
        self.order = topo_order(aux, parents)  # computation order (label names)
        experts = [MLP(embed_dim, core_dim)]
        for label in aux:
            ps = parents.get(label, [])
            experts.append(PosetExpert(
                embed_dim=embed_dim,
                hidden_dim=aux_dims[label],
                parent_dims={p: aux_dims[p] for p in ps},
                combine=combine,
                skip_dim=skip_dims.get(label, aux_dims[label]),
            ))
        # keep index-aligned with labels so get_params / masks work unchanged
        self.experts = nn.ModuleList(experts)
        self.mean_sources: set[str] = set()  # parents some child mean-ablates
        self.record = False                   # accumulate mean hidden per module
        self.recorded: dict[str, list] = {}   # label -> [sum (d,), count]
        self.capture = False                  # keep each module's full hidden (last forward)
        self.captured: dict[str, torch.Tensor] = {}

    def set_channel_ablation(self, edges: set[tuple[str, str]],
                             means: dict[str, torch.Tensor] | None = None) -> None:
        """Mean-ablate the parent->child channels in ``edges`` = {(child, parent)}.
        ``means`` (parent -> (d_p,)) fixes the replacement values; without it the
        batch mean is used. Pass an empty set to restore normal behaviour."""
        for label in self.labels[1:]:
            e = self.experts[self.labels.index(label)]
            e.mean_ablated, e.mean_values = set(), {}
        for child, parent in edges:
            expert = self.experts[self.labels.index(child)]
            assert parent in expert.parent_names, f"{parent!r} is not a parent of {child!r}"
            expert.mean_ablated.add(parent)
            if means is not None:
                expert.mean_values[parent] = means[parent]
        self.mean_sources = {parent for _, parent in edges}

    def _record(self, label: str, h: torch.Tensor) -> None:
        if self.capture:
            self.captured[label] = h.detach()
        if self.record:
            s = h.detach().float().sum(dim=(0, 1))
            n = h.shape[0] * h.shape[1]
            if label in self.recorded:
                self.recorded[label][0] += s
                self.recorded[label][1] += n
            else:
                self.recorded[label] = [s, n]

    def forward(self, x: torch.Tensor, fwd_mask: torch.Tensor, bck_mask: torch.Tensor) -> torch.Tensor:
        y = None
        if bool(fwd_mask[0]):
            core = freeze(self.experts[0], do_freeze=not bool(bck_mask[0]))
            y = core(x)

        hidden: dict[str, torch.Tensor | None] = {}
        for label in self.order:
            i = self.labels.index(label)
            w = fwd_mask[i]
            if not bool(w):
                if label in self.mean_sources:
                    # off, but a child needs its mean: compute hidden, add no output
                    h, _ = freeze(self.experts[i], do_freeze=True)(x, hidden)
                    hidden[label] = h
                    self._record(label, h)
                else:
                    hidden[label] = None
                continue
            expert = freeze(self.experts[i], do_freeze=not bool(bck_mask[i]))
            h, out = expert(x, hidden)
            hidden[label] = h
            self._record(label, h)
            if not bool(w == 1):  # fractional titration weight scales the output only
                out = w * out
            y = out if y is None else y + out

        return y if y is not None else torch.zeros_like(x)


class PosetBlock(MoEBlock):
    def __init__(self, *, embed_dim, num_heads, num_key_value, attn_bias, moe: PosetMoE) -> None:
        super().__init__(
            embed_dim=embed_dim, num_heads=num_heads, num_key_value=num_key_value,
            attn_bias=attn_bias, num_experts=1, core_dim=64, aux_dim=64,
        )
        self.moe = moe  # replace the placeholder MoE


class PosetMoETransformer(MoETransformer):
    """MoETransformer whose aux modules follow a poset. Reuses embed/attn/core,
    get_params, and forward from MoETransformer."""

    def __init__(self, config: PosetModelConfig, labels: list[str]) -> None:
        # Skip MoETransformer.__init__ (it would build plain blocks we replace);
        # set up the same embedding/unembedding, then poset blocks.
        Transformer.__init__(self, config)
        assert labels[0] == "core", "first label must be core"
        self.labels = labels
        self.embed = nn.Embedding(config.vocab_size, config.embed_dim)
        self.norm = nn.RMSNorm(config.embed_dim)
        self.unembed = nn.Linear(config.embed_dim, config.vocab_size, bias=True)

        align = 64
        rnd = lambda v: max(align, round(v / align) * align)
        core_dim = rnd(config.core_param_prc * config.mlp_dim)

        aux = labels[1:]
        for child, ps in config.parents.items():
            assert child in aux, f"unknown poset label {child!r}"
            assert all(p in aux for p in ps), f"unknown parent in {ps}"

        aux_dims = {
            l: rnd(config.aux_param_prcs.get(l, config.aux_param_prc) * config.mlp_dim)
            for l in aux
        }
        skip_dims = {}
        for l in aux:
            if config.parents.get(l):
                prc = config.skip_prcs.get(l, 1.0)
                skip_dims[l] = 0 if prc == 0 else (aux_dims[l] if config.combine == "gate" else rnd(prc * aux_dims[l]))

        self.blocks = nn.ModuleList([
            PosetBlock(
                embed_dim=config.embed_dim,
                num_heads=config.num_heads,
                num_key_value=config.num_key_value,
                attn_bias=config.attn_bias,
                moe=PosetMoE(
                    embed_dim=config.embed_dim,
                    core_dim=core_dim,
                    labels=labels,
                    aux_dims=aux_dims,
                    parents=config.parents,
                    combine=config.combine,
                    skip_dims=skip_dims,
                ),
            )
            for _ in range(config.num_layers)
        ])
        self.apply(self._init_weights)

    def set_channel_ablation(self, edges: set[tuple[str, str]],
                             means: list[dict[str, torch.Tensor]] | None = None) -> None:
        """Mean-ablate parent->child channels in every layer (see module docstring).
        ``means`` is one {parent: (d_p,)} dict per layer, e.g. from recorded_means()."""
        for i, block in enumerate(self.blocks):
            block.moe.set_channel_ablation(edges, None if means is None else means[i])

    def start_capture(self) -> None:
        """Keep each module's full hidden activations from the next forward."""
        for block in self.blocks:
            block.moe.capture, block.moe.captured = True, {}

    def captured_hidden(self) -> list[dict[str, torch.Tensor]]:
        """Stop capturing; return one {label: hidden (B, T, d)} dict per layer.
        Pass (e.g. batch-rolled) to set_channel_ablation as ``means`` to
        resample-ablate a channel."""
        out = []
        for block in self.blocks:
            block.moe.capture = False
            out.append(block.moe.captured)
            block.moe.captured = {}
        return out

    def start_recording(self) -> None:
        """Accumulate each module's mean hidden activation over later forwards."""
        for block in self.blocks:
            block.moe.record, block.moe.recorded = True, {}

    def recorded_means(self) -> list[dict[str, torch.Tensor]]:
        """Stop recording; return one {label: mean hidden (d,)} dict per layer."""
        out = []
        for block in self.blocks:
            block.moe.record = False
            out.append({l: s / n for l, (s, n) in block.moe.recorded.items()})
        return out
