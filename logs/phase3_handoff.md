# Phase 3B -> 3C Handoff (self-contained)

Segment 3C reads ONLY this file plus `docs/ARCHITECTURE_VERSIONS.md` and
`docs/QUANTIZATION_FORENSICS.md`. Anything not restated here is unavailable
to the adjudication. Reference models: `ref/float_model.py`, `ref/fixed_v1.py`,
`ref/fixed_v2.py`, engine in `ref/network.py` + `ref/apfixed.py`. Test vector:
`vectors/input_160x160x3_seed42.npy` (seed 42, deterministic, NOT a
calibration set). All 10 weight tensors SHA-256-verified against
`docs/EVIDENCE_MANIFEST.md` (`tools/verify_weights.py`, PASS).

## 1. Topology used (and why)

Both models run the DEPLOYED pipeline from `evidence/v1/pynqcode.py`
LAYERS -- Conv1(3->16)->Pool->Conv2(16->32)->Pool->Conv3(32->64)->
Conv4(64->128)->Pool->DetHead(128->45,1x1,linear) -- output **(20,20,45)**,
GRID_H=GRID_W=20, derived from the driver's own `GRID_H, GRID_W = 20, 20`
and confirmed structurally: Pool3 emits 40/2=20 spatial, DetHead is
kernel_size=1 (no further spatial reduction). This is **not** the
GlobalAvgPool+128->10 pipeline in `evidence/v1/tb_convolution.cpp` (a
standalone HLS testbench, never the deployed configuration).

v2 never ran (bitstream never programmed on hardware). v2's own abandoned
driver (`evidence/v2/cnn_detect_fpga_only.py`) implements a DIFFERENT,
incompatible head: 128->7 channels, computed in SOFTWARE (not on the FPGA),
10x10 grid -- it does not match the 45-channel weight tensors in
`evidence/orphan/weights/`, and no v2-specific weight set exists anywhere
in evidence. **Decision:** run the same v1 topology and same weights
through both builds' HLS numerics (src/v1 vs src/v2 `cnn_accelerator.cpp`
compute_row/Store_M logic), which isolates "does the numerics change alone
explain a divergence" from "is this a different network." This is flagged
here as a provenance caveat 3C must carry forward, not resolved by this
segment: **v2's real deployment target (128->7, softmax head, 10x10) was
never bit-accurately modeled**, only v2's arithmetic applied to v1's task.

## 2. Numerics, confirmed from source (not assumed)

| | v1 (`src/v1/cnn_accelerator.h`) | v2 (`src/v2/cnn_accelerator.h`) |
|---|---|---|
| data_t/weight_t | `ap_fixed<16,6>` default = **AP_TRN** (floor) / **AP_WRAP** | `ap_fixed<16,6,AP_RND_CONV,AP_SAT>` |
| accum_t | `ap_fixed<32,20>` default AP_TRN/AP_WRAP | `ap_fixed<36,22,AP_TRN,AP_SAT>` |
| prod_t | none -- product cast straight to accum_t | `ap_fixed<32,12,AP_RND_CONV,AP_SAT>`, explicit intermediate |
| accum pre-clamp [-32,31] | **unconditional**, all modes incl. DetHead (`cnn_accelerator.cpp:318-319`) | **relu_mode only** (P0-B); DetHead relies solely on data_t's own AP_SAT (`cnn_accelerator.cpp:516-527`) |
| offline weight/input quantizer | `pynqcode.py float_to_fixed16`: `.astype(np.int16)` = **truncate toward zero** (scale 1024) | `cnn_detect_fpga_only.py load_weights_file`: `np.round()` = round-half-to-even (scale 1024) |

MAC count (128 vs 256, TILE_M 16 vs 32) affects throughput only and does
**not** appear anywhere in `ref/network.py` -- confirmed no MAC-count
dependency in the numeric path.

The v1 truncate-toward-zero weight quantizer is NOT the same operation as
data_t's own AP_TRN (floor/truncate-toward-negative-infinity) -- they only
agree for non-negative values. This was flagged, not resolved, by Phase 2C;
`ref/network.py:quantize_weight_array` implements the driver's actual
`numpy.astype` behavior (trunc-toward-zero), not the ap_fixed type rule.

## 3. Per-layer instrumentation (seed42 vector, `ref/log_fixed_{v1,v2}_seed42.json`)

Format: accum range [min,max] (post-bias, pre-narrow) | A(effective/design,
design=padded to TILE_N=8 multiple) | wrap/sat events.

**v1:**
```
Conv1    [ -2.006,  2.013]  A=27/72    wrap=0 sat=0   act=[0.000, 1.903]
Conv2    [ -3.183,  2.273]  A=144/144  wrap=0 sat=0   act=[0.000, 2.111]
Conv3    [ -8.125,  3.342]  A=288/288  wrap=0 sat=0   act=[0.000, 3.342]
Conv4    [ -8.871,  7.823]  A=576/576  wrap=0 sat=0   act=[0.000, 7.799]
DetHead  [-18.513,  7.377]  A=128/128  wrap=0 sat=0   act=[-18.514, 6.199]
```
**v2:**
```
Conv1    [ -2.010,  2.021]  A=27/72    wrap=0 sat=0   act=[0.000, 1.913]
Conv2    [ -3.220,  2.300]  A=144/144  wrap=0 sat=0   act=[0.000, 2.145]
Conv3    [ -8.360,  3.460]  A=288/288  wrap=0 sat=0   act=[0.000, 3.460]
Conv4    [ -9.352,  8.227]  A=576/576  wrap=0 sat=0   act=[0.000, 8.203]
DetHead  [-19.661,  7.872]  A=128/128  wrap=0 sat=0   act=[-19.661, 6.534]
```
**Zero wrap and zero saturation events at seed42, both builds, all layers.**
This is a fact about this one input, not a proof of absence -- see Sec. 5.

## 4. Weight/bias extrema (`evidence/orphan/weights/`, verified hashes)

```
Conv1_w  [-0.335882,  0.351984]   Conv1_b  [-0.284779,  0.204128]
Conv2_w  [-0.353016,  0.399067]   Conv2_b  [-0.133906,  0.201982]
Conv3_w  [-0.414968,  0.326401]   Conv3_b  [-0.090847,  0.248654]
Conv4_w  [-0.425858,  0.429685]   Conv4_b  [-0.082111,  0.124559]
DetHead_w[-1.046102,  0.447071]   DetHead_b[-3.976290,  0.047505]
```
All weights fit comfortably inside ap_fixed<16,6>'s [-32, 31.999] range --
no weight-side saturation risk. `DetHead_b` min (-3.976) is the largest-
magnitude bias in the network; combined with the DetHead accumulator range
above ([-19.7, 7.9] worst case) confirms accumulation stays well inside
accum_t's headroom (±2^19 for v1, ±2^21 for v2) at this test vector.

## 5. Measured v1-vs-v2 divergence (seed42, `ref/results_*_seed42.npy`)

```
v1 vs v2   : max=1.175781  mean=0.306168  nonzero=17946/18000 elements (99.7%)
v1 vs float: max=1.399213  mean=0.369235
v2 vs float: max=0.226282  mean=0.063280
1 LSB = 1/1024 = 0.0009765625;  v1-vs-v2 max diff = 1204 LSBs
```
**Divergence is nonzero and large** -- not the "exactly zero, investigate
before trusting" signal the Phase 3 spec warned about. v2's numerics track
the float64 golden model roughly **5.8x more closely** (mean abs error
0.063 vs 0.369) than v1's do, on this vector. Two independent causes
compound: (a) AP_RND_CONV/round vs AP_TRN/trunc rounding direction, and
(b) v1's unconditional accum pre-clamp to exactly [-32,31] (not data_t's
true max 31.999...) applies even to DetHead logits, while v2 exempts the
linear path from that clamp. Both are confirmed from source (Sec. 2), not
inferred from the divergence alone.

## 6. Tool availability (verified this session)

- `vitis_hls`: **NOT FOUND** in PATH. Neither `src/v1/tb_convolution_dethead.cpp`
  (ported from `evidence/v1/tb_convolution.cpp`, 128->10 head, to the
  deployed 128->45 head) nor `src/v2/cnn_accel_tb.cpp` (the testbench
  `src/v2/cnn_accelerator.h`'s own changelog claims exists at v4.6.5 "D1"
  but is absent from every evidence directory -- a documented-but-missing
  gap, not fabricated) have been compiled or run. Both are marked NOT RUN
  in their own file headers. No pass/fail claim is made for either.
- Python 3.12.10, numpy 1.26.4, scipy 1.17.1 (pinned, `requirements.txt`).
- `tools/verify_weights.py`: PASS, all 10 tensors, SHA-256 verified.
- `pytest tests/`: 8/8 PASS (`tests/test_reference_models.py`) -- shape,
  finiteness, v1-vs-v2 nonzero divergence, v2-closer-to-float, accumulation
  depth vs layer geometry, zero wrap/sat at seed42, ReLU non-negativity.

## 7. Open questions for 3C (not decided here)

1. Format decision (weight_t/bias_t split recommended in Phase 2C,
   `docs/QUANTIZATION_FORENSICS.md`) was never applied to either build's
   typedefs -- both builds analyzed above use the AS-DEPLOYED/AS-IMPLEMENTED
   `ap_fixed<16,6>` for weight_t.
2. Whether a v1(measured)-vs-v2(numerically-simulated-only) speedup/accuracy
   comparison can be published at all, given v2 never ran on hardware and
   its real target head (128->7, 10x10) differs from what was modeled here.
3. Whether the v1 accum pre-clamp-to-[-32,31] behavior (Sec. 2, Sec. 5) is
   itself a defect worth flagging independent of the baseline question --
   it silently discards the top ~0.03% of data_t's representable range on
   every conv layer's output in the measured build.
