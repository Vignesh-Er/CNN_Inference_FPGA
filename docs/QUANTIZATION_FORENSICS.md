# Quantization Forensics

What scale the deployed system actually applied, what the documented recipe would have cost had
anyone followed it, and what the weight format should be.

Read set for this analysis: `logs/phase2_handoff.md`, `evidence/orphan/weights/*.npy` (10 files),
`evidence/v1/pynqcode.py`, `evidence/v2/cnn_detect_fpga_only.py`. No report, audit, or accelerator
source was opened.

---

## 2C.1 The Forensic Question — Answer

**World (a): the documentation was wrong; the runtime was right.**

Both runtime drivers apply **scale 1024**, which is correct for `ap_fixed<16,6>` (6 integer bits
including sign, 10 fractional bits, step 2⁻¹⁰). The header's prescribed `round(w * 64.0) / 64.0`
was never executed by any code in this repository.

**v1 — the build that produced all four measured screenshots**
`evidence/v1/pynqcode.py:39-45`:
```python
# 2. FIXED-POINT HELPERS — ap_fixed<16,10> (Q6.10)
FRAC_BITS = 10
SCALE     = 1 << FRAC_BITS                       # = 1024

def float_to_fixed16(arr):
    return (np.clip(arr, -31.9, 31.9) * SCALE).astype(np.int16)
```
Applied to weights and biases at `evidence/v1/pynqcode.py:157-158`:
```python
w_fixed = float_to_fixed16(w_float.flatten())
b_fixed = float_to_fixed16(b_float)
```
This is the weight path, not merely the activation path — `w_float`/`b_float` are the `.npy`
tensors loaded at lines 147-148.

**v2 — implemented, never run**
`evidence/v2/cnn_detect_fpga_only.py:46,76`:
```python
FP_SCALE = 1024
...
fixed = np.clip(np.round(raw * FP_SCALE), -32768, 32767).astype(np.int16)
```

**Consequence for the project's claims.** The measured 211.1–211.3 ms result was *not* produced by
a needlessly degraded model. The deployed quantization matched the real precision of the declared
format. The scale defect was confined to documentation — `src/v2/cnn_accelerator.h` (repaired in
2B) and the READMEs — and its danger was prospective: anyone re-exporting weights by following the
written recipe would have silently discarded 4 of 10 fractional bits. §2C.2 quantifies what that
would have cost.

### Sub-finding: v1 truncated where the header demanded rounding

`float_to_fixed16` converts with `.astype(np.int16)`, which truncates toward zero. It does not
round. The header (correctly, even while wrong about the scale) warns against exactly this:
"Using truncation … introduces systematic negative bias in weights that degrades detection
confidence scores by 2-5%."

So v1 — the only build ever run — carried a real but *different and much smaller* numerics defect
than the one documented: right scale, wrong rounding mode. v2's driver fixed it (`np.round`) but
v2 was never executed. Magnitudes are in §2C.2's third table: at scale 1024 truncation roughly
doubles quantization error versus rounding, but the absolute error stays ≤ 0.00098, which is
0.6–1.2 % of each layer's weight standard deviation. Second-order, not structural.

Note also that v1's own comment reads `ap_fixed<16,10> (Q6.10)`. As HLS syntax `ap_fixed<16,10>`
would mean 10 *integer* bits and is wrong, but `Q6.10` — 6 integer, 10 fractional — is exactly
right. The runtime author understood the format; the HLS header author did not. The two artifacts
disagreed, and the artifact that ran the hardware held the correct reading.

### Provenance caveat on the weights analysed

Neither driver loads from the committed `training/weights/` path.

- v1 reads `voc_data/weights/` and expects `{Conv1,Conv2,Conv3,Conv4,DetHead}_{w,b}.npy` — ten
  filenames that match the ten committed files exactly. Only the directory differs. It is a
  reasonable inference, **not a proven fact**, that the committed tensors are the deployed ones.
- v1 falls back to `_kaiming_init` random weights if that directory is absent
  (`evidence/v1/pynqcode.py:139,149-155`), silently. Nothing in this repo proves the directory
  existed on the board. The on-screen detections ("Person 53 %", "Person 58 %") are evidence that
  trained weights were present, since random init would not localise a person — but that is
  inference from a screenshot, not a log.
- v2 reads `kv260_hls_weights_qat/` (or `_fixed/`, or `weights/`) and expects
  `layer{0..3}_{weights,biases}.npy` plus `det_head_{weights,biases}.npy`. **No committed file
  matches any of those names.** v2's detection head is additionally reshaped to `(7, 128)` and
  computed in software, bypassing the accelerator (`evidence/v2/cnn_detect_fpga_only.py:96-97`),
  whereas the committed `DetHead_w.npy` is `(45, 128, 1, 1)`.

All numbers below therefore describe **the committed tensors**, tiered REPORT (file contents) and
DERIVED (arithmetic on them). They describe the deployed model only under the naming-match
inference stated above.

---

## 2C.2 Consequence of the Two Scales

All values DERIVED from `evidence/orphan/weights/*.npy` by the script recorded at the end of this
section. Formulas, with `s` the scale and `q_s(w) = round(w·s)/s`:

- max abs error = `max |q_s(w) − w|`
- RMS error = `sqrt(mean((q_s(w) − w)²))`
- RMS / σ = RMS error ÷ `std(w)` for that tensor
- frac → 0 = fraction of elements with `round(w·s) == 0` (annihilated by quantization)
- frac collapsed = fraction of elements sharing a scale-64 code with at least one element that had
  a *different* scale-1024 code — i.e. the fraction whose distinctness the coarse scale destroys

### Tensor statistics

| Tensor | shape | n | max abs | σ |
|---|---|---|---|---|
| Conv1_w | (16,3,3,3) | 432 | 0.351984 | 0.140414 |
| Conv1_b | (16,) | 16 | 0.284779 | 0.110072 |
| Conv2_w | (32,16,3,3) | 4 608 | 0.399067 | 0.083723 |
| Conv2_b | (32,) | 32 | 0.201982 | 0.078554 |
| Conv3_w | (64,32,3,3) | 18 432 | 0.414968 | 0.063163 |
| Conv3_b | (64,) | 64 | 0.248654 | 0.067889 |
| Conv4_w | (128,64,3,3) | 73 728 | **0.429685** | 0.047025 |
| Conv4_b | (128,) | 128 | 0.124559 | 0.040672 |
| DetHead_w | (45,128,1,1) | 5 760 | **1.046102** | 0.089383 |
| DetHead_b | (45,) | 45 | **3.976290** | 0.984753 |

Confirms both figures cited in the handoff: max |conv weight| = 0.429685 (Conv4_w) and DetHead
bias min = −3.976290. **It also corrects the premise carried into this segment:** 0.4297 is the
largest *convolution* weight, but `DetHead_w` reaches 1.046102 — 2.4× larger — and the largest
magnitude anywhere in the parameter set is the detection-head bias at 3.976290. The format
decision in §2C.3 is bound by those two, not by the conv weights.

### Scale 64 (the documented recipe — never executed)

| Tensor | max abs err | RMS err | RMS / σ | frac → 0 | frac collapsed | distinct codes |
|---|---|---|---|---|---|---|
| Conv1_w | 0.0078110 | 0.0045152 | 3.22 % | 3.24 % | 98.84 % | 41 |
| Conv1_b | 0.0070992 | 0.0042899 | 3.90 % | 6.25 % | 43.75 % | 12 |
| Conv2_w | 0.0078110 | 0.0045140 | 5.39 % | 7.75 % | 99.91 % | 44 |
| Conv2_b | 0.0074906 | 0.0040252 | 5.12 % | 9.38 % | 81.25 % | 15 |
| Conv3_w | 0.0078119 | 0.0044884 | 7.11 % | 10.02 % | 99.97 % | 43 |
| Conv3_b | 0.0076831 | 0.0042282 | 6.23 % | 6.25 % | 93.75 % | 18 |
| Conv4_w | 0.0078125 | 0.0044974 | **9.56 %** | **14.63 %** | 99.996 % | 47 |
| Conv4_b | 0.0078121 | 0.0043919 | **10.80 %** | 7.03 % | 99.22 % | 12 |
| DetHead_w | 0.0078108 | 0.0045078 | 5.04 % | 7.55 % | 99.69 % | 64 |
| DetHead_b | 0.0077768 | 0.0049153 | 0.50 % | 4.44 % | 91.11 % | 10 |

### Scale 1024 (what actually ran)

| Tensor | max abs err | RMS err | RMS / σ | frac → 0 | distinct codes |
|---|---|---|---|---|---|
| Conv1_w | 0.00048652 | 0.00028212 | 0.201 % | 0.46 % | 311 |
| Conv1_b | 0.00043193 | 0.00023199 | 0.211 % | 0.00 % | 16 |
| Conv2_w | 0.00048811 | 0.00028134 | 0.336 % | 0.43 % | 481 |
| Conv2_b | 0.00048407 | 0.00028281 | 0.360 % | 3.13 % | 32 |
| Conv3_w | 0.00048827 | 0.00028140 | 0.446 % | 0.58 % | 479 |
| Conv3_b | 0.00048392 | 0.00029903 | 0.440 % | 0.00 % | 58 |
| Conv4_w | 0.00048828 | 0.00028117 | 0.598 % | 0.94 % | 530 |
| Conv4_b | 0.00048782 | 0.00027484 | 0.676 % | 0.00 % | 88 |
| DetHead_w | 0.00048828 | 0.00027940 | 0.313 % | 0.35 % | 526 |
| DetHead_b | 0.00048703 | 0.00025653 | 0.026 % | 0.00 % | 29 |

### What the documented recipe would have cost

The damage is concentrated in the deepest and widest layer, `Conv4_w` (73 728 of the 103 245
parameters, 71 % of the model):

- **14.63 % of Conv4 weights would quantize to exactly zero** — roughly one in seven connections
  deleted outright. At scale 1024 that figure is 0.94 %.
- Quantization noise would rise from 0.60 % to **9.56 %** of the layer's weight standard
  deviation — a 16× increase, and large enough to be a first-order perturbation of the layer
  rather than a rounding detail.
- Conv4_w would be represented by **47 distinct codes instead of 530**, an 11× loss of resolution.
- Across every conv tensor, **98.8–99.997 % of weights** lose distinctness they had at scale 1024.

The trend is monotonic with depth (RMS/σ at scale 64: Conv1 3.2 % → Conv2 5.4 % → Conv3 7.1 % →
Conv4 9.6 %) because σ shrinks layer by layer while the quantization step is fixed. The deeper the
layer, the worse the coarse scale hurts. This is the concrete content of the PR15 prohibition: the
recipe was not a harmless typo, and any future weight re-export that follows it will materially
degrade the model.

### Truncation versus rounding, both at scale 1024 (v1's actual defect)

| Tensor | round max err | trunc max err | round RMS | trunc RMS | trunc mean bias |
|---|---|---|---|---|---|
| Conv1_w | 0.00048652 | 0.00097504 | 0.00028212 | 0.00055514 | +5.38e−06 |
| Conv2_w | 0.00048811 | 0.00097642 | 0.00028134 | 0.00056342 | +2.31e−05 |
| Conv3_w | 0.00048827 | 0.00097644 | 0.00028140 | 0.00056283 | +2.90e−05 |
| Conv4_w | 0.00048828 | 0.00097656 | 0.00028117 | 0.00056274 | +3.47e−05 |
| DetHead_w | 0.00048828 | 0.00097644 | 0.00027940 | 0.00055921 | +9.46e−05 |
| DetHead_b | 0.00048703 | 0.00095555 | 0.00025653 | 0.00063495 | +3.11e−04 |

Truncation doubles both the worst-case and the RMS error but leaves it at ~1.2 % of σ for the worst
tensor (Conv4_w: 0.00056274 / 0.047025). The mean bias is small and — because `.astype` truncates
toward zero rather than toward −∞ — it is not the uniformly negative shift the header warns about;
it is a shrink-toward-zero bias whose sign per tensor follows the sign imbalance of that tensor.
Real, worth fixing, not remotely comparable to the 16× penalty of the wrong scale.

### Reproduction

Script: `tools/quant_forensics.py` (committed with this document). Run against
`evidence/orphan/weights/`. Uses only numpy; deterministic; no hardware.

---

## 2C.3 Format Decision

**Recommendation (written decision only — no typedef is changed in this phase).**

Split the single `weight_t` into two types and leave `data_t` alone:

| Type | Current | Recommended | Range | Frac bits | Step |
|---|---|---|---|---|---|
| `weight_t` (weights) | `ap_fixed<16,6>` | `ap_fixed<16,2>` | [−2, +2) | 14 | 6.104e−05 |
| `bias_t` (new, biases) | shares `weight_t` | `ap_fixed<16,4>` | [−8, +8) | 12 | 2.441e−04 |
| `data_t` (activations) | `ap_fixed<16,6>` | **unchanged** | [−32, +32) | 10 | 9.766e−04 |

### Bit-level justification

`ap_fixed<W,I>` counts `I` integer bits *including sign*, so the representable range is
[−2^(I−1), 2^(I−1) − 2^−(W−I)] and the step is 2^−(W−I).

*Weights.* The largest weight magnitude in the parameter set is `DetHead_w` at 1.046102. `I = 1`
gives [−1, +1) and **would saturate it**; `I = 2` gives [−2, +2), leaving 1.91× headroom. That buys
14 fractional bits instead of 10 — a **16× finer step**, which would drop worst-case weight
quantization error from 4.88e−04 to 3.05e−05 and Conv4_w's RMS/σ from 0.598 % to roughly 0.037 %.

Note this is one bit weaker than the premise this segment was handed. Reasoning from
max |conv weight| = 0.4297 alone suggests `I = 1` and 5 recovered bits; the detection-head weights
at 1.046102 forbid it. The correct recovery is 4 bits, not 5.

*Biases.* `DetHead_b` reaches −3.976290. `I = 3` gives [−4, +4) — it fits, with 1.006× headroom,
which is not headroom at all: any retrain, any BN re-fold, any recalibration nudges it past −4 and
it saturates silently. `I = 4` gives [−8, +8) and 2.01× headroom for 12 fractional bits, a 4×
finer step. Recommend `I = 4`; treat `I = 3` as rejected on brittleness, not on arithmetic.

*Activations.* Cannot be narrowed. See the constraint below.

### The constraint that stops this going further

**Activation range is unmeasured and unmeasurable from this repository.** `data_t` bounds post-ReLU
feature maps, whose dynamic range is a property of the activations, not the weights. Nothing in
this repo records it: there is no calibration image set, no activation histogram, no profiling log.
The weights say nothing useful about it — a layer with small weights can still produce large
activations through accumulation over 64–128 input channels. So `data_t` stays at `ap_fixed<16,6>`
until someone measures the real range, and the 5 apparently-wasted integer bits in `data_t` are
**not** demonstrably wasted; they are unquantified headroom.

A second coupling: the three types meet in the multiply-accumulate. `prod_t` is currently
`ap_fixed<32,12>`, matching `<16,6> × <16,6>` (6+6 integer, 10+10 fractional). Moving `weight_t` to
`<16,2>` makes the natural product `<32,8>` with 24 fractional bits, and `accum_t`'s integer/
fractional split (`<36,22>`) must be re-derived against the new product format and the 3×3×128
accumulation depth. Changing `weight_t` in isolation, without re-deriving `prod_t` and `accum_t`,
would be a silent precision regression rather than an improvement.

A third, practical one: both runtime drivers apply a single scalar scale to every tensor
(`SCALE = 1 << 10`, `FP_SCALE = 1024`). Splitting weight and bias formats means the host side must
apply **1 << 14** to weights and **1 << 12** to biases, per tensor. That is a driver change in
lockstep with the typedef change; a mismatch on either side is a silent, catastrophic scaling bug
with no compile-time signal.

### What must be verified before adoption

1. **Activation ranges per layer**, from a calibration set that does not yet exist. Blocks any
   `data_t` change; does not block the weight/bias change.
2. **`prod_t` and `accum_t` re-derivation** against `weight_t = <16,2>`, including worst-case
   accumulation growth over 3×3×128 terms.
3. **Driver scale split** — separate constants for weights (2¹⁴), biases (2¹²), activations (2¹⁰),
   applied per tensor, with an assertion that each tensor's max magnitude fits its declared range
   before `.astype(np.int16)`.
4. **A numerical reference comparison** — Phase 3's reference model — showing the new formats
   reproduce the float32 model at least as closely as the current ones. No such comparison exists
   for any configuration today (no csim or cosim log exists for either build), so this
   recommendation is currently untested in both directions.
5. **Re-export of weights with `np.round`, not `.astype`**, closing the v1 truncation defect at the
   same time.

Until 1–5 are done, this is a decision on paper. No typedef in `src/v1/` or `src/v2/` was changed
in this phase.

---

## 2C.4 Explicitly Out of Scope — Do Not Attempt Later

**Per-layer activation sparsity / residue analysis is out of scope and must not be attempted from
the artifacts in this repository.**

The non-zero fraction `d` that such an analysis would report is a property of **post-ReLU
activations**, which depend jointly on the weights, the biases, and the input image distribution.
It cannot be derived from the weight tensors. Computing a "sparsity" figure from weights and
labelling it activation sparsity would be a category error that produces a confident, precise,
wrong number.

Obtaining it legitimately requires a calibration image set representative of the deployment
distribution, run through the network with per-layer activation capture. This repository contains
no image set, no calibration script, and no activation dump. The board is damaged and unavailable,
so it cannot be produced now either.

Recorded here so that a future phase does not mistake the absence of this analysis for an
oversight. It is a deliberate exclusion with a stated reason.
