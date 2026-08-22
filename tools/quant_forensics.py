import numpy as np, os, json

WD = r"C:\Users\vigne\cnn_inference_fpga\target\evidence\orphan\weights"
LAYERS = ["Conv1", "Conv2", "Conv3", "Conv4", "DetHead"]

def q_round(x, s):   # np.round = banker's rounding (round-half-to-even)
    return np.round(x * s) / s

def q_trunc(x, s):   # .astype(np.int16) = truncation toward zero
    return (x * s).astype(np.int16).astype(np.float64) / s

out = {}
for L in LAYERS:
    for kind in ["w", "b"]:
        p = os.path.join(WD, f"{L}_{kind}.npy")
        a = np.load(p).astype(np.float64).ravel()
        rec = {
            "shape": list(np.load(p).shape),
            "n": int(a.size),
            "min": float(a.min()), "max": float(a.max()),
            "absmax": float(np.abs(a).max()),
            "std": float(a.std()),
        }
        for s in [64, 1024]:
            qr = q_round(a, s)
            qt = q_trunc(a, s)
            er, et = qr - a, qt - a
            # distinct codes
            cr = np.round(a * s).astype(np.int64)
            rec[f"s{s}"] = {
                "round_maxabs": float(np.abs(er).max()),
                "round_rms": float(np.sqrt((er**2).mean())),
                "round_rms_over_std": float(np.sqrt((er**2).mean()) / a.std()) if a.std() > 0 else None,
                "trunc_maxabs": float(np.abs(et).max()),
                "trunc_rms": float(np.sqrt((et**2).mean())),
                "trunc_mean_bias": float(et.mean()),
                "distinct_codes": int(np.unique(cr).size),
                "frac_to_zero": float((cr == 0).mean()),
            }
        # collapse: weights distinguishable at 1024 but identical at 64
        c1024 = np.round(a * 1024).astype(np.int64)
        c64 = np.round(a * 64).astype(np.int64)
        # for each coarse bucket, does it contain >1 distinct fine code?
        order = np.argsort(c64, kind="stable")
        c64s, c1024s = c64[order], c1024[order]
        collapsed = np.zeros(a.size, dtype=bool)
        i = 0
        while i < c64s.size:
            j = i
            while j < c64s.size and c64s[j] == c64s[i]:
                j += 1
            if np.unique(c1024s[i:j]).size > 1:
                collapsed[i:j] = True
            i = j
        frac = collapsed.mean()
        rec["frac_collapsed_64"] = float(frac)
        out[f"{L}_{kind}"] = rec

print(json.dumps(out, indent=1))
