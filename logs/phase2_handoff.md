# Phase 2B → 2C Handoff

Self-contained. Segment 2C should need only this file plus the weight `.npy` files and the two
runtime driver files named below.

---

## What 2B did

Repaired documented defects Phase 1 already adjudicated: the ap_fixed<16,6> scale description
(header said 64.0/1-in-64, corrected to 1024.0/1-in-1024 throughout `src/v2/cnn_accelerator.h`),
internal contradictions (v4.6.9 banner → v4.6.13, 128-MAC banner → 256-MAC), DMA/stream language
removed, and a prohibition sweep on FPS/cycle-budget framing. Full detail: `logs/phase2b_edits.md`.
Build reconciliation: `docs/ARCHITECTURE_VERSIONS.md`.

**2B did not touch weights, runtime code, or typedefs.** That is 2C's job.

---

## 2C.1 — The forensic question, pre-located

The header (`src/v2/cnn_accelerator.h:27-35`, now repaired) PRESCRIBES:
```
w_q = ap_fixed<16,6>(round_half_to_even(w_folded * 1024.0) / 1024.0)
```
(originally written with `* 64.0 / 64.0` — that was the documentation defect 2B fixed).

**What the runtime code actually does — found during 2B's search, not yet analyzed:**

`evidence/v1/pynqcode.py:39-45` (produced all four measured screenshots):
```python
# 2. FIXED-POINT HELPERS — ap_fixed<16,10> (Q6.10)
FRAC_BITS = 10
SCALE     = 1 << FRAC_BITS                # = 1024

def float_to_fixed16(arr):
    return (np.clip(arr, -31.9, 31.9) * SCALE).astype(np.int16)
```

`evidence/v2/cnn_detect_fpga_only.py:46,76`:
```python
FP_SCALE = 1024
...
fixed = np.clip(np.round(raw * FP_SCALE), -32768, 32767).astype(np.int16)
```

Both runtime drivers use **1024**, not 64. This is a preliminary observation from 2B's grep, not
a completed forensic analysis — 2C must:
1. Confirm this is the actual weight-conversion path (not just activation quantization) by reading
   the full context around these lines and tracing where `.npy` weights enter `float_to_fixed16`
   / the `FP_SCALE` multiply.
2. Determine whether this makes it **World (a)** (docs wrong, runtime/hardware fine) as the
   preliminary grep suggests, or whether a different scale is applied somewhere else in the
   weight-loading path that these greps missed (e.g. a separate BN-folding script not in this
   repo, or a discrepancy between how weights vs. biases vs. activations are scaled).
3. If World (a) is confirmed: the measured 211 ms hardware result was NOT produced by a
   needlessly degraded model — the deployed quantization matches the format's real precision.
   This changes 1C.4's "strongest defensible position" in a positive direction and should be
   stated plainly in `docs/QUANTIZATION_FORENSICS.md`.

## Files to read (only these — do not open reports, audit, or full source)

- `evidence/orphan/weights/*.npy` — 10 files: Conv1-4 weights+biases, DetHead weights+biases
- `evidence/v1/pynqcode.py` — v1 runtime driver, lines 39-48 already located above
- `evidence/v2/cnn_detect_fpga_only.py` — v2 runtime driver, lines 46,76 already located above

## Known weight statistics (for sanity-check only, not authoritative — verify independently)

Max |conv weight| across the trained model ≈ 0.4297 (cited in Phase 2 task spec; verify against
the actual `.npy` files, do not trust this number blind).

DetHead bias min ≈ −3.9763 (cited in Phase 2 task spec; verify independently).

## Scope fence — do not cross (per 2C.4)

Do not attempt per-layer activation sparsity or residue analysis. That requires post-ReLU
activation statistics from a calibration image set, which does not exist in this repo. Weight
distributions alone cannot substitute for activation distributions. Record this as an explicit
out-of-scope note in the forensics doc.

## What 2C must produce

`docs/QUANTIZATION_FORENSICS.md` containing:
1. The forensic answer (World a/b/c) with file:line citation
2. Per-layer error table (max abs error, RMS error, error/weight-stddev, fraction of weights
   colliding under the coarser scale) comparing scale=64 vs scale=1024, DERIVED with formulas shown
3. A written format recommendation for weight_t (not applied — decision only), with the bit-budget
   justification and the activation/bias range-coupling constraint stated explicitly
4. The out-of-scope note for activation sparsity analysis

Do not open `docs/CLAIMS_AUDIT.md`, `logs/phase0.md`, or any `Report/`/`report/` files — none of
that is needed for this question and reading them would widen scope unnecessarily on the most
expensive model tier.
