# Architecture Versions — v1 vs v2 Reconciliation

Two structurally different builds exist in this project. They are never interchangeable and must
always be named explicitly. This document states, for each, what the source defines, what was
synthesized/implemented, what was measured, and what was not.

---

## v1 — Measured Build

**Bitstream:** `evidence/v1/design_1_wrapper.bit`, header date 2026-02-17 21:15:53.

**Source defines** (`src/v1/cnn_accelerator.h:96-99`):
```
TILE_M  16   // Output channels unrolled
TILE_N  8    // Input channels unrolled
TILE_R  8    // Spatial tile height
TILE_C  8    // Spatial tile width
```
128 parallel MACs (16×8).

**Data types** (`src/v1/cnn_accelerator.h:88-90`):
```
data_t   = ap_fixed<16, 6>            // default AP_TRN / AP_WRAP
weight_t = ap_fixed<16, 6>            // default AP_TRN / AP_WRAP
accum_t  = ap_fixed<32, 20>
```
No explicit rounding or saturation mode — HLS defaults apply: truncation (`AP_TRN`) and wrap-on-
overflow (`AP_WRAP`).

**HLS synthesis:** `evidence/v1/Report/cnn_accel_top_csynth.rpt`, dated Feb 17 2026.
- Target clock: 6.67 ns (150 MHz).
- **Hierarchical slack: −0.07 ns — target NOT met at HLS scheduling level** (`Report/csynth.rpt:22`).
- Resources: BRAM_18K 16, DSP 138, FF 20,124, LUT 39,579 (`Report/cnn_accel_top_csynth.rpt:74`).

**Vivado implementation:** No implementation-level timing report exists for v1 in this repository.
Only the bitstream and `.hwh` are present (`evidence/v1/`); there is no `report/` directory
alongside them. Whether the implemented v1 bitstream closed timing at 150 MHz, at 142.857 MHz (v2's
rate), or elsewhere is **not documented** by any artifact in this repo.

**Measurements — the only real hardware numbers in this project.** Four screenshots
(`evidence/measured/`), two captures per configuration:

| Configuration | Capture | FPS | Pre-proc | Inference | Post-proc | Total |
|---|---|---|---|---|---|---|
| PS-only (CPU, YOLOv3-Tiny 416×416) | 091723 | 1.6 | 7.1 ms | 522.6 ms | 96.1 ms | 625.8 ms |
| PS-only (CPU, YOLOv3-Tiny 416×416) | 092107 | 1.6 | 9.4 ms | 511.5 ms | 95.7 ms | 616.6 ms |
| PS+PL (custom CNN, 160×160) | 154949 | 4.5 | 2.3 ms | 211.1 ms | 1.7 ms | 215.1 ms |
| PS+PL (custom CNN, 160×160) | 163143 | 4.6 | 3.2 ms | 211.3 ms | 1.7 ms | 216.2 ms |

Report both captures and their spread; never one as canonical. PS-only and PS+PL run **different
networks at different resolutions** (`evidence/v1/pynq_ps_only.py:18,80` vs.
`evidence/v1/pynqcode.py:89-114`) — they are not a before/after pair for the same workload, and no
valid speedup factor can be computed between them (see `docs/CLAIMS_PROHIBITED.md` PR1).

**Architecture — no DMA, no AXI4-Stream.** The HLS IP drives DDR directly through four AXI4
master ports (`src/v1/cnn_accelerator.cpp:525-531`):
```
m_axi port=input_data  bundle=gmem_in
m_axi port=output_data bundle=gmem_out
m_axi port=weights     bundle=gmem_param
m_axi port=biases      bundle=gmem_bias
```
connected via an AXI SmartConnect to the PS. `evidence/v1/design_1_wrapper.hwh` IP inventory
confirms: `axi_interconnect`, `cnn_accel_top`, `proc_sys_reset`, `smartconnect`,
`zynq_ultra_ps_e` — no `axi_dma`, no AXI4-Stream IP of any kind.

**Root-cause candidate for the measured 211 ms — burst widening disabled on every master.**
`evidence/v1/Report/csynth.rpt:193-216` ("All M_AXI Variable Accesses"): every one of the seven
access rows for `gmem_bias`, `gmem_in` (×3), `gmem_out` (×3), `gmem_param` shows `Widen Fail`:
"Could not widen since type i16 size is greater than or equal to the max_widen_bitwidth threshold
of 0." Two accesses additionally fail burst inference outright: `gmem_in` at `LB_Load_Col`
(`cnn_accelerator.cpp:115:9`) and `gmem_param` at `Load_TileN` (`cnn_accelerator.cpp:182:9`), both
"Access call is in the conditional branch." `max_widen_bitwidth` of 0 means burst widening was
never enabled for this run — the entire memory path stayed at native 16-bit transfers on a
128-bit-capable interconnect. Tier: REPORT. This is the leading candidate explanation for why
measured inference (211.1–211.3 ms) is memory-bound rather than compute-bound.

**Validation:** No C-simulation or co-simulation log exists for v1 (Phase 0 gap #7). The only
committed testbench (`evidence/v1/tb_convolution.cpp`) targets a 128→10 classification head; the
deployed design implements a 128→45 detection head (`training/weights/DetHead_w.npy` shape
(45,128,1,1)). The testbench cannot exercise the deployed hardware's output stage.

---

## v2 — Implemented, Never Run

**Bitstream:** `evidence/v2/design_1_wrapper.bit`, header date 2026-03-14 22:09:37.

**Source defines** (`src/v2/cnn_accelerator.h:336-339`):
```
TILE_M  32   // Output channels unrolled
TILE_N  8    // Input channels unrolled
TILE_R  8    // Spatial tile height
TILE_C  32   // Spatial tile width
```
256 parallel MACs (32×8) — double v1. (Repaired in `src/v2/cnn_accelerator.h`: the file's own
banner previously described the v1 parameters; see `logs/phase2b_edits.md`.)

**Data types** (`src/v2/cnn_accelerator.h:294-300`):
```
data_t   = ap_fixed<16, 6, AP_RND_CONV, AP_SAT>
weight_t = ap_fixed<16, 6, AP_RND_CONV, AP_SAT>
accum_t  = ap_fixed<36, 22, AP_TRN, AP_SAT>
prod_t   = ap_fixed<32, 12, AP_RND_CONV, AP_SAT>
inv_t    = ap_fixed<32, 1,  AP_RND_CONV, AP_SAT>
CNN_ACCEL_VERSION = 0x00040613  // v4.6.13
```
`ap_fixed<16,6>`: 6 integer bits (including sign), **10 fractional bits**. Step 2⁻¹⁰ = 1/1024.
Representable range [−32, +31.9990234375]. (Repaired: source previously stated scale 64.0 / step
1/64 / max 31.984375 throughout — see `logs/phase2b_edits.md` and `docs/CLAIMS_PROHIBITED.md` PR15.)

**HLS synthesis:** **No HLS synthesis report exists for v2 anywhere in this repository** (Phase 0
gap #1). There is no way to confirm resource inference, timing at the HLS level, or whether any
of the changelog's claimed fixes (S1–S8, Fix1–Fix13, P0–P3, R1–R4, A1–C3) behave as described.

**Vivado implementation:** `evidence/v2/report/`, dated Mar 14 2026.
- Clock: `design_1_wrapper_clock_utilization_routed.rpt:59` — clk_pl_0 period 7.000 ns =
  **142.857 MHz** (not 150 MHz).
- Timing: `design_1_wrapper_timing_summary_routed.rpt` — "All user specified timing constraints
  are met." Worst slack +0.063 ns.
- Routing: `design_1_wrapper_route_status.rpt` — 0 nets with routing errors.
- Resources (`design_1_wrapper_utilization_placed.rpt`): CLB LUTs 22,138 (18.90%), CLB Registers
  23,362 (9.97%), Block RAM Tile 52 (36.11%), URAM 16 (25.00%), DSPs 188 (15.06%).
- Power (`design_1_wrapper_power_routed.rpt`): Total on-chip 3.111 W — PS8 2.419 W (78%), CLB
  Logic 0.103 W, Signals 0.114 W, DSPs 0.030 W, device static 0.304 W. Confidence Level: Medium
  (no switching-activity file supplied).

**Measurements: none.** v2 was never deployed to hardware. No screenshot, log, or runtime figure
of any kind exists for this build. Every performance number previously associated with v2 (54 ms
inference, 18.5 FPS, "Verified 10 FPS budget") was a hand-computed target-cycle sum in source
comments, not a measured or synthesized result — see `src/v2/cnn_accelerator.h` (repaired to state
this explicitly) and `docs/CLAIMS_PROHIBITED.md` PR2–PR4.

**Architecture — same as v1, no DMA, no AXI4-Stream.** Four AXI4 master ports
(`src/v2/cnn_accelerator.cpp:790-796`): `gmem_in`, `gmem_out`, `gmem_param`, `gmem_bias`, via
SmartConnect. `evidence/v2/design_1_wrapper.hwh` IP inventory: `cnn_accel_top`, `proc_sys_reset`,
`smartconnect`, `xlconcat`, `zynq_ultra_ps_e` — no `axi_dma`, no AXI4-Stream IP.

**Validation:** No C-simulation or co-simulation log exists for v2 (Phase 0 gap #7). "Production-
hardened" and "50+ optimizations, deployed and synthesized" are unsupported for this build — the
changelog entries are real (`src/v2/cnn_accelerator.h`, v4.1–v4.6.13), but no test, synthesis, or
runtime evidence confirms any of them behaves as described. See `docs/CLAIMS_AUDIT.md` §1C.1
(C047, C070).

---

## Side-by-Side Summary

| | v1 | v2 |
|---|---|---|
| Bitstream date | 2026-02-17 21:15:53 | 2026-03-14 22:09:37 |
| MACs | 128 (16×8) | 256 (32×8) |
| Weight/activation format | ap_fixed<16,6>, AP_TRN/AP_WRAP (default) | ap_fixed<16,6>, AP_RND_CONV/AP_SAT |
| HLS synthesis report | Yes (Feb 17 2026) | **No — does not exist** |
| HLS target met? | No — slack −0.07 ns | N/A (no report) |
| Vivado implementation report | **No — does not exist** | Yes (Mar 14 2026) |
| Implemented clock | Unknown (no report) | 142.857 MHz, timing met, 0 routing errors |
| Hardware measurement | **Yes — 4 screenshots** | **No — never run** |
| C-sim / co-sim log | No | No |

The two builds cannot be merged into a single performance narrative. Every number in this project
must state which build it describes and whether it is MEASURED, REPORT, DERIVED, or ESTIMATE tier.

---

## What This Project Can Actually Claim

1. v1, on real hardware, ran a custom 160×160 4-layer CNN at 4.5–4.6 FPS (211.1–211.3 ms
   in-accelerator, 215.1–216.2 ms end-to-end), across two captures.
2. The measured latency is memory-bound: burst widening was disabled on every AXI master
   (`Report/csynth.rpt:193-216`), keeping the design at native 16-bit DDR transfers.
3. v2 raises tiling to 256 MACs and closes timing at 142.857 MHz with clean routing, but was never
   synthesized in HLS and never run.
4. No valid comparison exists between v1's PS+PL result and the PS-only CPU result — they are two
   different networks at two different resolutions, not a before/after pair.
