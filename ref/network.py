"""
Shared network definition + compute engine for the float / fixed_v1 / fixed_v2
reference models.

Layer table is copied verbatim (name, mode, H, W, Cin, Cout, K) from the
DEPLOYED driver evidence/v1/pynqcode.py LAYERS list -- this is the actual
network topology that produced the measured screenshots, including the
20x20x45 detection head (NOT a GlobalAvgPool + 10-class head; that pipeline
only exists in the standalone HLS testbench evidence/v1/tb_convolution.cpp
and was never the deployed configuration). See docs/ARCHITECTURE_VERSIONS.md
and logs/phase3_handoff.md for the provenance of this choice.

v2 never ran end-to-end (bitstream never programmed onto hardware -- see
Phase 1/2 findings), and v2's own abandoned driver
(evidence/v2/cnn_detect_fpga_only.py) uses a DIFFERENT, incompatible head
(128->7 channels, computed in SOFTWARE, 10x10 grid) that does not match the
128->45 weight tensors in evidence/orphan/weights/. Because no v2-specific
weight set exists, this reference model runs the SAME topology and SAME
weights through both v1 and v2's HLS numerics (src/v1 vs src/v2
cnn_accelerator.cpp), which is the only way to isolate "does the numerics
change (rounding/saturation/accum width) alone explain a divergence" from
"is this a different network." That isolation is exactly Phase 3's purpose.
"""
import numpy as np
from ref.apfixed import APFixedType, AP_TRN, AP_RND_CONV, AP_WRAP, AP_SAT, accumulate_step

LAYERS = [
    ("Conv1",   "conv_relu",   160, 160,   3,  16, 3),
    ("Pool1",   "maxpool",     160, 160,  16,  16, 3),
    ("Conv2",   "conv_relu",    80,  80,  16,  32, 3),
    ("Pool2",   "maxpool",      80,  80,  32,  32, 3),
    ("Conv3",   "conv_relu",    40,  40,  32,  64, 3),
    ("Conv4",   "conv_relu",    40,  40,  64, 128, 3),
    ("Pool3",   "maxpool",      40,  40, 128, 128, 3),
    ("DetHead", "conv_linear",  20,  20, 128,  45, 1),
]
GRID_H, GRID_W, DET_CHANNELS = 20, 20, 45
TILE_N = 8  # from cnn_accelerator.h, both v1 and v2

PROFILES = {
    "float": None,  # handled specially: no quantization anywhere
    "v1": {
        "data": APFixedType(16, 6, AP_TRN, AP_WRAP),
        "weight": APFixedType(16, 6, AP_TRN, AP_WRAP),
        "accum": APFixedType(32, 20, AP_TRN, AP_WRAP),
        "prod": None,
        "clamp_bounds": (-32.0, 31.0),   # accum_t(-32)/accum_t(31) literal constants in source
        "always_clamp": True,            # v1 clamps BEFORE the relu/linear branch, unconditionally
        "weight_quant": "trunc_toward_zero",  # pynqcode.py float_to_fixed16: .astype(np.int16)
    },
    "v2": {
        "data": APFixedType(16, 6, AP_RND_CONV, AP_SAT),
        "weight": APFixedType(16, 6, AP_RND_CONV, AP_SAT),
        "accum": APFixedType(36, 22, AP_TRN, AP_SAT),
        "prod": APFixedType(32, 12, AP_RND_CONV, AP_SAT),
        "clamp_bounds": (-32.0, 31.0),
        "always_clamp": False,           # v2 clamps ONLY for relu_mode; linear (DetHead) relies on data_t AP_SAT
        "weight_quant": "round_half_even",  # cnn_detect_fpga_only.py load_weights_file: np.round
    },
}


def quantize_weight_array(arr, profile):
    """Offline weight/bias/input quantization -- this is the numpy-side
    quantizer baked into the PS driver scripts, NOT the ap_fixed type's own
    Q/O rule. Per Phase 2C forensics, v1's driver truncates toward zero
    (numpy .astype(int16)) while v2's driver rounds (numpy.round). Both use
    scale=1024."""
    if profile is None:
        return arr.astype(np.float64)
    scale = 1024.0
    if profile["weight_quant"] == "trunc_toward_zero":
        clipped = np.clip(arr, -31.9, 31.9)
        raw = np.trunc(clipped * scale).astype(np.int16)
    elif profile["weight_quant"] == "round_half_even":
        raw = np.clip(np.round(arr * scale), -32768, 32767).astype(np.int16)
    else:
        raise ValueError(profile["weight_quant"])
    return raw.astype(np.float64) / scale


def _tap_order(in_channels, K):
    """Reproduce the exact hardware accumulation order:
    Acc_TileN -> Conv_KY -> Conv_KX -> (unrolled) MAC_N, per
    src/v1/cnn_accelerator.cpp compute_row(). Zero-padded lanes
    (n >= in_channels within a partial tile) contribute 0 and are skipped
    here for speed -- they do not change the numeric result, only the cycle
    count (design-depth vs effective-depth, both reported)."""
    num_tiles_n = (in_channels + TILE_N - 1) // TILE_N
    taps = []
    for tile_n in range(num_tiles_n):
        for ky in range(K):
            for kx in range(K):
                for n_local in range(TILE_N):
                    n = tile_n * TILE_N + n_local
                    if n < in_channels:
                        taps.append((n, ky, kx))
    return taps, num_tiles_n * TILE_N * K * K  # (effective taps, design-depth incl. zero pad)


def conv_layer(x, w, b, K, mode, profile, layer_name, log):
    """x: (H,W,Cin) float64 in data_t-grid values (already quantized).
    w: (Cout,Cin,K,K), b: (Cout,) already quantized via quantize_weight_array.
    Returns y: (H,W,Cout) float64 in data_t-grid values.
    """
    H, W, Cin = x.shape
    Cout = w.shape[0]
    pad = K // 2
    padded = np.zeros((H + 2 * pad, W + 2 * pad, Cin), dtype=np.float64)
    padded[pad:pad + H, pad:pad + W, :] = x

    taps, design_depth = _tap_order(Cin, K)

    if profile is None:
        # Plain float64 accumulation -- golden path, no quantization.
        acc = np.zeros((H, W, Cout), dtype=np.float64)
        for (n, ky, kx) in taps:
            shifted = padded[ky:ky + H, kx:kx + W, n]
            acc += shifted[:, :, None] * w[:, n, ky, kx][None, None, :]
        acc += b[None, None, :]
        if mode == "conv_relu":
            y = np.maximum(acc, 0.0)
        else:
            y = acc
        log[layer_name] = {
            "accum_min": float(acc.min()), "accum_max": float(acc.max()),
            "accum_depth_effective": len(taps), "accum_depth_design": design_depth,
            "wrap_events": 0, "sat_events": 0,
            "act_min": float(y.min()), "act_max": float(y.max()), "act_mean": float(y.mean()),
        }
        return y

    accum_t = profile["accum"]
    prod_t = profile["prod"]
    data_t = profile["data"]

    running_int = np.zeros((H, W, Cout), dtype=np.float64)  # raw ints at accum_t scale
    total_wrap = 0
    total_sat = 0
    accum_running_min = np.inf
    accum_running_max = -np.inf

    for (n, ky, kx) in taps:
        shifted = padded[ky:ky + H, kx:kx + W, n]
        term = shifted[:, :, None] * w[:, n, ky, kx][None, None, :]  # exact product, (H,W,Cout)
        if prod_t is not None:
            term, prod_events = prod_t.quantize(term)
            total_wrap += prod_events["wrap"]
            total_sat += prod_events["sat"]
        running_int, events = accumulate_step(running_int, term, accum_t)
        total_wrap += events["wrap"]
        total_sat += events["sat"]
        cur_val = running_int / accum_t.scale
        accum_running_min = min(accum_running_min, float(cur_val.min()))
        accum_running_max = max(accum_running_max, float(cur_val.max()))

    # Bias add -- also goes through accum_t's accumulate_step (matches
    # `val = psum[m][c] + (accum_t)bias_cache[out_ch]`).
    bias_bcast = np.broadcast_to(b[None, None, :], (H, W, Cout))
    running_int, events = accumulate_step(running_int, bias_bcast, accum_t)
    total_wrap += events["wrap"]
    total_sat += events["sat"]

    val = running_int / accum_t.scale
    accum_running_min = min(accum_running_min, float(val.min()))
    accum_running_max = max(accum_running_max, float(val.max()))

    lo, hi = profile["clamp_bounds"]
    do_clamp = profile["always_clamp"] or (mode == "conv_relu")
    if do_clamp:
        val = np.clip(val, lo, hi)

    if mode == "conv_relu":
        val = np.maximum(val, 0.0)

    y, narrow_events = data_t.quantize(val)
    total_wrap += narrow_events["wrap"]
    total_sat += narrow_events["sat"]

    log[layer_name] = {
        "accum_min": accum_running_min, "accum_max": accum_running_max,
        "accum_depth_effective": len(taps), "accum_depth_design": design_depth,
        "wrap_events": total_wrap, "sat_events": total_sat,
        "act_min": float(y.min()), "act_max": float(y.max()), "act_mean": float(y.mean()),
    }
    return y


def maxpool_layer(x, layer_name, log):
    H, W, C = x.shape
    oh, ow = H // 2, W // 2
    y = np.maximum(
        np.maximum(x[0:2 * oh:2, 0:2 * ow:2, :], x[0:2 * oh:2, 1:2 * ow:2, :]),
        np.maximum(x[1:2 * oh:2, 0:2 * ow:2, :], x[1:2 * oh:2, 1:2 * ow:2, :]),
    )
    log[layer_name] = {
        "accum_min": None, "accum_max": None, "accum_depth_effective": 4, "accum_depth_design": 4,
        "wrap_events": 0, "sat_events": 0,
        "act_min": float(y.min()), "act_max": float(y.max()), "act_mean": float(y.mean()),
    }
    return y


def run_network(input_img, weights, biases, profile_name):
    """input_img: (160,160,3) float32/float64 in [0,1] (raw vector domain,
    NOT yet preprocessed). weights/biases: dict[layer_name] -> np.ndarray
    (float32, unquantized, as loaded from evidence/orphan/weights/).
    profile_name: 'float' | 'v1' | 'v2'.

    Returns (output (20,20,45) float64, log dict).
    """
    profile = PROFILES[profile_name]
    log = {}

    # PS-side preprocessing: (img/127.5) - 1.0, per evidence/v1/pynqcode.py line 356-357.
    img = (input_img.astype(np.float64) / 127.5) - 1.0
    x = quantize_weight_array(img, profile)

    qw = {name: quantize_weight_array(w.astype(np.float64), profile) for name, w in weights.items()}
    qb = {name: quantize_weight_array(b.astype(np.float64), profile) for name, b in biases.items()}

    for name, mode, H, W, Cin, Cout, K in LAYERS:
        assert x.shape == (H, W, Cin), f"{name}: expected input {(H,W,Cin)}, got {x.shape}"
        if mode == "maxpool":
            x = maxpool_layer(x, name, log)
        else:
            x = conv_layer(x, qw[name], qb[name], K, mode, profile, name, log)

    assert x.shape == (GRID_H, GRID_W, DET_CHANNELS)
    return x, log
