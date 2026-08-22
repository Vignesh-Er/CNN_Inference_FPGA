#!/usr/bin/env python3
"""Bit-accurate reference model for the IMPLEMENTED-BUT-NEVER-RUN build
(src/v2):
  data_t/weight_t  ap_fixed<16,6>, AP_RND_CONV (round-half-to-even) / AP_SAT
  prod_t           ap_fixed<32,12>, AP_RND_CONV / AP_SAT (explicit, between
                   the exact product and the accum_t cast)
  accum_t          ap_fixed<36,22>, AP_TRN / AP_SAT
  accum pre-clamp to [-32,31] applied ONLY for relu_mode; the linear path
    (DetHead) has NO manual pre-clamp and relies solely on data_t's own
    AP_SAT during the narrowing cast -- this is a genuine architectural
    difference from v1, not just a rounding-mode difference (see P0-B in
    src/v2/cnn_accelerator.h and the compute_row Store_M block in
    src/v2/cnn_accelerator.cpp).
  offline weight/input quantizer: numpy.round (round-half-to-even) -- this
    IS the same direction as ap_fixed AP_RND_CONV.

v2's own bitstream was never programmed onto hardware (Phase 1 finding);
this model exists to show what would come out if the numerics alone
(rounding/saturation/accumulator width) were applied on the SAME weights
and SAME topology as the measured v1 build.
"""
import sys, os, json
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))
import numpy as np
from ref.network import run_network
from ref.weights_io import load_weights


def main():
    img01 = np.load("vectors/input_160x160x3_seed42.npy")
    img255 = img01 * 255.0

    weights, biases = load_weights()
    out, log = run_network(img255, weights, biases, "v2")

    np.save("ref/results_fixed_v2_seed42.npy", out)
    with open("ref/log_fixed_v2_seed42.json", "w") as f:
        json.dump(log, f, indent=2)

    total_wrap = sum(s["wrap_events"] for s in log.values())
    total_sat = sum(s["sat_events"] for s in log.values())
    print(f"fixed_v2: output shape={out.shape} min={out.min():.6f} max={out.max():.6f}")
    print(f"  total wrap events={total_wrap}  total sat events={total_sat}")
    for name, s in log.items():
        amin = s["accum_min"]; amax = s["accum_max"]
        arange = f"[{amin:9.4f},{amax:9.4f}]" if amin is not None else "n/a"
        print(f"  {name:10s} accum={arange} A(eff/design)={s['accum_depth_effective']:4d}/"
              f"{s['accum_depth_design']:4d} wrap={s['wrap_events']:4d} sat={s['sat_events']:4d} "
              f"act=[{s['act_min']:9.4f},{s['act_max']:9.4f}]")


if __name__ == "__main__":
    main()
