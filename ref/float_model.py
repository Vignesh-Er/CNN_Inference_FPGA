#!/usr/bin/env python3
"""Golden float64 reference model (no ap_fixed quantization anywhere).
Not a hardware model -- this is the numerical target both fixed-point
builds are trying to approximate."""
import sys, os, json
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))
import numpy as np
from ref.network import run_network
from ref.weights_io import load_weights


def main():
    vec_path = "vectors/input_160x160x3_seed42.npy"
    img01 = np.load(vec_path)  # [0,1] range
    # LAYERS/preprocessing expects an image on the driver's raw scale (0-255
    # equivalent) before the (img/127.5)-1.0 step -- our seed42 vector is
    # already normalized to [0,1], so scale to [0,255] first to match what
    # cv2 frame capture would produce.
    img255 = img01 * 255.0

    weights, biases = load_weights()
    out, log = run_network(img255, weights, biases, "float")

    os.makedirs("ref", exist_ok=True)
    np.save("ref/results_float_seed42.npy", out)
    with open("ref/log_float_seed42.json", "w") as f:
        json.dump(log, f, indent=2)

    print(f"float_model: output shape={out.shape} min={out.min():.6f} max={out.max():.6f}")
    for name, s in log.items():
        print(f"  {name:10s} act=[{s['act_min']:9.4f},{s['act_max']:9.4f}] mean={s['act_mean']:9.5f}")


if __name__ == "__main__":
    main()
