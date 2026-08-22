import os, sys, subprocess
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))
import numpy as np
import pytest

from ref.network import run_network, GRID_H, GRID_W, DET_CHANNELS
from ref.weights_io import load_weights

VEC_PATH = "vectors/input_160x160x3_seed42.npy"


@pytest.fixture(scope="module")
def vector():
    if not os.path.exists(VEC_PATH):
        subprocess.run([sys.executable, "-m", "tools.gen_vectors"], check=True)
    return np.load(VEC_PATH)


@pytest.fixture(scope="module")
def weights():
    return load_weights()


@pytest.fixture(scope="module")
def outputs(vector, weights):
    w, b = weights
    img255 = vector * 255.0
    results = {}
    for profile in ("float", "v1", "v2"):
        out, log = run_network(img255, w, b, profile)
        results[profile] = (out, log)
    return results


def test_weight_tensor_count(weights):
    w, b = weights
    assert set(w.keys()) == {"Conv1", "Conv2", "Conv3", "Conv4", "DetHead"}
    assert set(b.keys()) == {"Conv1", "Conv2", "Conv3", "Conv4", "DetHead"}


def test_output_shape_is_20x20x45(outputs):
    for name, (out, _) in outputs.items():
        assert out.shape == (GRID_H, GRID_W, DET_CHANNELS), f"{name}: wrong shape {out.shape}"


def test_output_is_finite(outputs):
    for name, (out, _) in outputs.items():
        assert np.all(np.isfinite(out)), f"{name}: non-finite values present"


def test_v1_v2_divergence_is_nonzero(outputs):
    """A divergence of exactly zero between v1 and v2 would mean the
    rounding/saturation/accumulator-width differences between the two
    typedefs (ap_fixed<16,6> AP_TRN/AP_WRAP vs AP_RND_CONV/AP_SAT, accum_t
    <32,20> vs <36,22>, and the relu-only pre-clamp in v2) are not actually
    being exercised by this model -- a defect in the reference model, not a
    real property of the hardware. Per Phase 3 spec correction C1."""
    v1, _ = outputs["v1"]
    v2, _ = outputs["v2"]
    diff = np.abs(v1 - v2)
    assert diff.max() > 0.0, "v1 and v2 outputs are bit-identical -- investigate before trusting this model"
    assert np.count_nonzero(diff) > 0


def test_v2_tracks_float_golden_more_closely_than_v1(outputs):
    """v2's rounding (AP_RND_CONV, matches numpy round-half-to-even) is
    designed to match the float32 training path; v1 truncates. This is a
    property check, not a tautology -- if it ever flips, the model or the
    typedefs changed and Phase 3C's baseline conclusions need re-review."""
    fl, _ = outputs["float"]
    v1, _ = outputs["v1"]
    v2, _ = outputs["v2"]
    err_v1 = np.abs(v1 - fl).mean()
    err_v2 = np.abs(v2 - fl).mean()
    assert err_v2 < err_v1


def test_accumulation_depth_matches_layer_geometry(outputs):
    """A = Cin * K * K for conv layers (design depth, including zero-padded
    lanes up to the next TILE_N=8 multiple)."""
    _, log = outputs["v1"]
    expected_design = {
        "Conv1": 8 * 3 * 3,     # Cin=3 padded to TILE_N=8
        "Conv2": 16 * 3 * 3,
        "Conv3": 32 * 3 * 3,
        "Conv4": 64 * 3 * 3,
        "DetHead": 128 * 1 * 1,
    }
    for name, expected in expected_design.items():
        assert log[name]["accum_depth_design"] == expected, name


def test_no_wrap_or_saturation_at_seed42(outputs):
    """Documents the observed behavior at this specific seed/vector: no
    accumulator overflow was triggered by either build's numerics on this
    input. This is NOT a proof that overflow can't happen (see
    logs/phase3_handoff.md for the reasoning) -- just a recorded fact for
    this test vector, so a future run that DOES see wrap/sat events is
    immediately visible as a regression against this baseline."""
    for name in ("v1", "v2"):
        _, log = outputs[name]
        total_wrap = sum(s["wrap_events"] for s in log.values())
        total_sat = sum(s["sat_events"] for s in log.values())
        assert total_wrap == 0
        assert total_sat == 0


def test_v1_relu_layers_never_negative(outputs):
    out_v1, log_v1 = outputs["v1"]
    for name in ("Conv1", "Conv2", "Conv3", "Conv4"):
        assert log_v1[name]["act_min"] >= 0.0, f"{name}: ReLU violated"
