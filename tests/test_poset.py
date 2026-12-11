"""Unit tests for the poset GRAM model and training schedules (CPU, tiny model)."""

import dataclasses

import pytest
import torch

from src.model.poset import topo_order
from src.run.experiment.poset.train import LABELS, build_model, stories_model_config

CPU = torch.device("cpu")


def mask(*mods):
    return torch.tensor([l in mods for l in LABELS])


def make(combine, c_width=0.25, skip=1.0, layers=2):
    cfg = stories_model_config("tiny", combine=combine, aux_param_prcs={"C": c_width},
                               skip_prcs={"C": skip})
    cfg = dataclasses.replace(cfg, num_layers=layers)
    torch.manual_seed(0)
    return build_model(cfg, CPU, torch.float32)


TOK = torch.randint(2, 4096, (2, 16))
TGT = torch.randint(2, 4096, (2, 16))
MODES = [("add", 1.0), ("sum", 1.0), ("sum", 0.0), ("gate", 1.0), ("gate", 0.0)]


def test_topo_order():
    assert topo_order(["C", "A", "B"], {"C": ["A", "B"]}) == ["A", "B", "C"]
    with pytest.raises(ValueError):
        topo_order(["A", "B"], {"A": ["B"], "B": ["A"]})


@pytest.mark.parametrize("combine,skip", MODES)
def test_backward_mask_routes_gradient(combine, skip):
    """A C batch (forward all, backward C) produces gradient only in C."""
    m = make(combine, skip=skip)
    _, loss = m(TOK, TGT, mask(*LABELS), mask("C"))
    loss.backward()
    for l in LABELS:
        got = any(p.grad is not None and p.grad.abs().sum() > 0 for p in m.get_params(l))
        assert got == (l == "C"), l


@pytest.mark.parametrize("skip", [1.0, 0.0])
def test_gate_closes_exactly_without_a_parent(skip):
    m = make("gate", skip=skip).eval()
    with torch.no_grad():
        # perturb C's weights so the check is not trivially true at init
        for p in m.get_params("C"):
            p.add_(torch.randn_like(p) * 0.1)
        for prof in [("core", "B", "C"), ("core", "A", "C"), ("core", "C")]:
            with_c, _ = m(TOK, None, mask(*prof), mask())
            without, _ = m(TOK, None, mask(*[x for x in prof if x != "C"]), mask())
            assert torch.equal(with_c, without), prof


@pytest.mark.parametrize("combine", ["sum", "gate"])
def test_channel_mean_ablation(combine):
    m = make(combine).eval()
    full = mask(*LABELS)
    with torch.no_grad():
        normal, _ = m(TOK, None, full, mask())
        m.set_channel_ablation({("C", "A")})
        ablated, _ = m(TOK, None, full, mask())
        c_off, _ = m(TOK, None, mask("core", "A", "B"), mask())
        # A off but its mean still feeds C: the gate stays open
        a_off, _ = m(TOK, None, mask("core", "B", "C"), mask())
        m.set_channel_ablation(set())
        restored, _ = m(TOK, None, full, mask())
        b_only, _ = m(TOK, None, mask("core", "B"), mask())
    assert not torch.allclose(normal, ablated)
    assert not torch.allclose(ablated, c_off)
    assert not torch.allclose(a_off, b_only)
    assert torch.equal(normal, restored)


def test_mean_ablation_removes_token_specific_parent_info():
    m = make("gate")
    e = m.blocks[0].moe.experts[LABELS.index("C")]
    e.mean_ablated = {"A"}
    x = torch.randn(1, 4, 64)
    hA = torch.randn(1, 4, e.parent_proj["A"].in_features)
    hB = torch.randn(1, 4, e.parent_proj["B"].in_features)
    hA2 = hA.clone()
    hA2[0, 0] += 1.0
    hA2[0, 1] -= 1.0  # same mean, different tokens
    with torch.no_grad():
        h1, _ = e(x, {"A": hA, "B": hB})
        h2, _ = e(x, {"A": hA2, "B": hB})
    assert torch.allclose(h1, h2, atol=1e-6)


def test_recorded_means_match_batch_means_single_layer():
    m = make("gate", layers=1).eval()
    full = mask(*LABELS)
    with torch.no_grad():
        m.start_recording()
        m(TOK, None, full, mask())
        means = m.recorded_means()
        m.set_channel_ablation({("C", "A")})
        batch_mean, _ = m(TOK, None, full, mask())
        m.set_channel_ablation({("C", "A")}, means)
        fixed_mean, _ = m(TOK, None, full, mask())
    assert torch.allclose(batch_mean, fixed_mean, atol=1e-5)


def test_c_width_is_configurable():
    small = make("gate", c_width=0.25)
    big = make("gate", c_width=0.5)
    c = LABELS.index("C")
    assert small.blocks[0].moe.experts[c].hidden_dim < big.blocks[0].moe.experts[c].hidden_dim


@pytest.mark.parametrize("combine", ["sum", "gate"])
def test_resample_from_same_input_is_identity(combine):
    """Feeding C the parent's activations captured on the same input changes nothing;
    from a different input it does."""
    m = make(combine).eval()
    full = mask(*LABELS)
    other = torch.randint(2, 4096, TOK.shape)
    with torch.no_grad():
        normal, _ = m(TOK, None, full, mask())
        m.start_capture()
        m(TOK, None, full, mask())
        same = m.captured_hidden()
        m.start_capture()
        m(other, None, full, mask())
        diff = m.captured_hidden()
        m.set_channel_ablation({("C", "A")}, [{"A": h["A"]} for h in same])
        resampled_same, _ = m(TOK, None, full, mask())
        m.set_channel_ablation({("C", "A")}, [{"A": h["A"]} for h in diff])
        resampled_diff, _ = m(TOK, None, full, mask())
        m.set_channel_ablation(set())
    assert torch.allclose(normal, resampled_same, atol=1e-5)
    assert not torch.allclose(normal, resampled_diff, atol=1e-3)
