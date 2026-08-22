# Prohibited Claims

Assertions that must never appear again in this project, in any file: README, paper, slides,
source comments, or commit messages.

Every prohibition carries a **substitute** and a **tier**. A prohibition without a substitute
will be violated by whoever next writes the README — if something may not be said, what may be
said in its place must be written down beside it.

Two rules govern every substitute below:
- **Name the build.** v1 (bitstream 2026-02-17, run on hardware) and v2 (bitstream 2026-03-14,
  never run) are different systems. A number without a build is a defect.
- **Report both captures.** Each measured configuration has two screenshots with different
  numbers. Report the pair and its spread; never one value as canonical.

---

## PR0 — Project framing: "deployment and validation" of v2 as a unified current system
**Claims:** C001
**Reason:** The opening sentence frames both v1 and v2 as a single "system deployed and
validated" and the following sections consistently describe v2 as the current build while citing
performance figures that do not exist for v2 or belong to v1. v2 was never deployed on the KV260
and neither build was validated (no csim/cosim log exists for any build, Phase 0 gap #7).
**Substitute:** "This project presents the design and implementation of a CNN inference accelerator
in HLS. Two builds exist: v1 (bitstream 2026-02-17, HLS-synthesized, implemented, and measured on
hardware) and v2 (bitstream 2026-03-14, Vivado-implemented, never run). Build v1 was demonstrated
on hardware; build v2 was implemented and timing-closed but never deployed or validated."
**Tier:** REPORT (build status) + statement of v2 deployment/validation gap.

## PR0b — "Deployed and synthesized utilizing exactly 50+ recorded optimization passes"
**Claims:** C047
**Reason:** States that the accelerator "was fully deployed and synthesized," used in the v2
README section describing v2. v2 has no synthesis report (Phase 0 gap #1) and was never deployed
or measured on hardware (Phase 0 gap #2). The verb is the violation, not the changelog count.
**Substitute:** "The v2 source header records 50+ numbered design changes across v4.1–v4.6.13
(REPORT, `Version_2_0/sources/cnn_accelerator.h` changelog). Build v2 was not synthesized or
deployed; it was implemented by Vivado and timing-closed, but the design has no synthesis report
and no runtime measurement."
**Tier:** REPORT (source changelog, implementation status).

---

## PR1 — "11.66× speedup" / "nearly 12× faster" / "exceeds the 2× requirement"
**Claims:** C002, C015, C016, C031, C067
**Reason:** Divides a CPU figure by a fabricated 54 ms FPGA figure that no artifact supports and
that the measurements contradict by ~4×. Even recomputed with real numbers, it compares two
different networks at two different resolutions and is not a speedup.
**Substitute:** State the two pipelines separately, as absolutes. If a cross-pipeline observation
is required: "Two different detection pipelines were measured on the same board: YOLOv3-Tiny at
416×416 on the CPU (616.6 ms, 625.8 ms) and a custom 4-layer network at 160×160 on PS+PL
(215.1 ms, 216.2 ms). The networks and input resolutions differ (input pixel count by 6.76×), so
the ratio is not an acceleration factor."
**Tier:** MEASURED (the four latencies) + DERIVED (the 6.76× resolution ratio).

## PR2 — "18.5 FPS" as measured or achieved throughput
**Claims:** C003, C008, C038
**Reason:** Appears in no synthesis report, no runtime log, and no screenshot. It is the quotient
of a hand-summed target-cycle estimate in a source comment.
**Substitute:** "Measured PS+PL throughput: 4.5 FPS and 4.6 FPS across two captures (v1)." If the
design intent must be stated: "The v2 source header sets a design target of 18.5 FPS; the target
was never measured."
**Tier:** MEASURED (4.5/4.6 FPS) / ESTIMATE, explicitly labelled a target (18.5 FPS).

## PR3 — "54 ms" inference latency / "Median Inference Latency: 54 ms"
**Claims:** C007, C014, C037, C051
**Reason:** No artifact contains it. Measured in-accelerator latency is 211.1 ms and 211.3 ms —
off by roughly a factor of four.
**Substitute:** "Measured FPGA inference: 211.1 ms and 211.3 ms; end-to-end 215.1 ms and 216.2 ms
(v1, two captures)."
**Tier:** MEASURED.

## PR4 — "~8.1 Million Cycles" total, the per-layer cycle/latency table, and "Verified 10 FPS budget"
**Claims:** C009, C039, C095
**Reason:** Hand-computed per-layer estimates in a source comment, presented as fact. The word
"Verified" is specifically false: no artifact exists for v2 against which anything could be
verified.
**Substitute:** Delete the table, or reproduce it under the heading "Design target (never
measured)" with the source line cited. For real cycle data, cite the v1 HLS report:
"v1 synthesised total latency 213,829,142 cycles (1.426 s) at the 6.67 ns target
(`Report/cnn_accel_top_csynth.rpt:32`)" — noting this is an HLS estimate for a single top-level
invocation, not a per-frame inference time.
**Tier:** ESTIMATE (targets, labelled) / REPORT (HLS latency).

## PR5 — Resource table labelled "Post-Implementation": LUT ~43,000 (37%), FF ~25,000 (11%), BRAM 23 (8%), DSP48E2 270 (21%)
**Claims:** C017, C018, C019, C020, C021, C052, C053, C054, C055, C071
**Reason:** These are the pre-synthesis *target* figures from the source header, relabelled
"Post-Implementation." The real post-place report says otherwise, and the BRAM figure additionally
uses a different counting unit (BRAM_18K vs Block RAM Tile).
**Substitute:** "v2 post-implementation utilisation: 22,138 LUT (18.90%), 23,362 FF (9.97%),
52 Block RAM tiles (36.11%), 16 URAM (25.00%), 188 DSP (15.06%)
(`Version_2_0/report/design_1_wrapper_utilization_placed.rpt`). v1 HLS estimate: 39,579 LUT,
20,124 FF, 16 BRAM_18K, 138 DSP (`Report/cnn_accel_top_csynth.rpt:74`)."
**Tier:** REPORT.

## PR6 — Power breakdown: "~3.2 W total, DSP Array ~1.8 W, BRAM & LUTRAM ~0.6 W, DDR AXI ~0.5 W, Control ~0.3 W"
**Claims:** C022, C023, C024, C025, C026, C056, C057
**Reason:** The composition is invented. The real report puts DSPs at 0.030 W (not 1.8 W, ~60×
apart) and omits nothing more important than PS8 at 2.419 W — 78% of total on-chip power, absent
from the claimed breakdown entirely. The claim implies the PL dominates power draw; the report
shows the ARM PS does.
**Substitute:** "v2 vectorless power estimate: 3.111 W total on-chip, of which PS8 2.419 W, CLB
Logic 0.103 W, Signals 0.114 W, DSPs 0.030 W, device static 0.304 W. Confidence Level: Medium; no
switching-activity file was supplied (`Version_2_0/report/design_1_wrapper_power_routed.rpt`)."
The "vectorless, Medium confidence" qualifier is mandatory wherever this number appears.
**Tier:** REPORT.

## PR7 — "0.172 J vs 1.323 J per image" and "87% energy reduction"
**Claims:** C027, C028, C029, C058, C059, C060, C068
**Reason:** Arithmetic on two unsupported inputs: a fabricated 54 ms and a CPU power figure
(2.1 W) that appears nowhere in the repo and was never measured. No energy measurement of any
kind exists.
**Substitute:** Delete. Energy per inference cannot be stated at any tier. If a bound is wanted:
"Energy per inference was not measured. A vectorless total-power estimate (3.111 W, Medium
confidence) exists for v2, but v2 was never run, so it cannot be combined with any measured
latency."
**Tier:** NONE — the claim is deleted, not restated.

## PR8 — "Bit-exact", "<1 LSB error against PyTorch floats", "guaranteeing", "matching software reference"
**Claims:** C005, C012, C033, C069
**Reason:** No C-simulation log, no co-simulation log, no numerical comparison against any
reference exists for either build (Phase 0 gap #7). Additionally, v1 — the only build ever run —
uses default `AP_TRN`/`AP_WRAP` with no rounding or saturation control, so wrap-on-overflow was
active in the measured hardware.
**Substitute:** "The v2 source specifies `AP_RND_CONV` rounding and `AP_SAT` saturation
(`Version_2_0/sources/cnn_accelerator.h:294`). No numerical verification against a float reference
is recorded in this repository. The v1 build, which produced all hardware measurements, used the
`ap_fixed` defaults (`AP_TRN`/`AP_WRAP`). An explicit saturating clamp to [−32, 31] immediately
before the accumulator-to-activation narrowing cast structurally prevents wrap at that cast; wrap
remained available only inside the 32-bit accumulator, where software reference modelling of one
synthetic input observed a 28,319× margin to overflow."
**Tier:** REPORT (type declarations) + explicit statement of the verification gap.

**Amendment (Phase 3C).** The reason text above states that because v1 uses `AP_TRN`/`AP_WRAP`
with "no rounding or saturation control", *"wrap-on-overflow was active in the measured hardware."*
The type declaration is correct; **the consequence is overstated and must not be repeated.** Phase
3C established that v1's unconditional pre-clamp to [−32, 31] executes immediately before the
`accum_t`→`data_t` narrowing cast, so every value entering that cast is already inside `data_t`'s
representable range and wrap there is unreachable *by construction, independent of input*. The
dangerous wrap site — a full-scale sign flip at the narrowing cast — was structurally closed in the
measured build. See `docs/FORMAT_DECISION.md` §1. PR8's prohibition on *bit-exactness* claims
stands unchanged; only the wrap-exposure characterisation is corrected.

## PR9 — "Clock Frequency: 150 MHz"
**Claims:** C006, C036
**Reason:** v2's implemented clock is 142.857 MHz. For v1, 150 MHz was the HLS target and the v1
synthesis report shows slack −0.07 ns against it — the target was not met at scheduling level, and
no v1 implementation timing report exists at all.
**Substitute:** "v2: implemented PL clock 142.857 MHz (7.000 ns), worst slack +0.063 ns, all
timing constraints met, 0 routing errors. v1: HLS compile target 6.67 ns (150 MHz), HLS scheduling
slack −0.07 ns (target not met); no implementation timing report exists for v1."
**Tier:** REPORT.

## PR10 — "128 parallel MACs (TILE_M=16 × TILE_N=8)" applied to v2 / "128 total MACs = 32×8"
**Claims:** C004, C032, C048, C062, C087
**Reason:** True of v1 only. v2 defines TILE_M=32, TILE_N=8 = **256** MACs. The banner text in the
v2 header is stale v1 prose contradicting its own `#define`s 329 lines below, and
"128 total MACs = 32×8" is arithmetically wrong on its face.
**Substitute:** "v1: TILE_M=16 × TILE_N=8 = 128 parallel MACs. v2: TILE_M=32 × TILE_N=8 = 256
parallel MACs." Note the v2 figure is a source-level parallelism parameter, not a measured
throughput.
**Tier:** REPORT (source `#define`s) + DERIVED (the product).

## PR11 — "Detection Head (128→7 channels)" and "Output (10×10×7 tensor)"
**Claims:** C034, C035
**Reason:** The only committed detection-head weight file is `DetHead_w.npy` with shape
(45,128,1,1), and the runtime driver that produced the measured screenshots computes
DET_CHANNELS = 3 anchors × 15 = 45 at 20×20 spatial. No 7-channel weight file exists anywhere.
The documented topology describes a head the project does not have.
**Substitute:** "Detection head: 128→45 channels, 1×1, linear (3 anchors × (5 + 10 classes)).
Output 20×20×45 (`training/weights/DetHead_w.npy`, `pynq/pynqcode.py:89-91,111`)."
**Tier:** REPORT (weight tensor shape, driver source) + DERIVED (3×15=45).

## PR12 — "Vitis HLS 2023.1 / Vivado 2023.1"
**Claims:** C030, C064
**Reason:** Every committed report header and both bitstream headers state 2024.2. No artifact
in the repo was produced by a 2023.1 toolchain.
**Substitute:** "Vitis HLS 2024.2 and Vivado 2024.2 (Build 5238294, 8 Nov 2024), per every
committed report header and both bitstream headers."
**Tier:** REPORT.

## PR13 — Weight-variant table: "Person Sigmoid 0.742 / Objectness 0.018 / Detection Score 0.656", and "clearly outperforms others"
**Claims:** C065, C066
**Reason:** No evaluation script, dataset, methodology, or log exists for any of these numbers
(Phase 0 gap #5). Five of the six listed weight directories are not in the repository at all.
**Substitute:** Delete. No accuracy claim of any kind may be made. If detection behaviour must be
described: "The demonstrated build produced person detections with on-screen confidences of 53%
and 58% in the two captured frames; no quantitative accuracy evaluation was performed."
**Tier:** MEASURED (the two on-screen confidence values only, as anecdote, not as accuracy).

## PR14 — "Production-hardened implementation"
**Claim:** C070
**Reason:** Asserts a validation state with zero validation artifacts. The only committed
testbench targets a 128→10 classification head that neither build deploys.
**Substitute:** "The design includes runtime bounds-checking guards and documented failure modes.
It has not been functionally verified against a reference implementation in this repository."
**Tier:** REPORT (guards present in source) + explicit gap statement.

## PR15 — "Scale factor = 64.0", "steps of 1/64", "[-32.0, 31.984375]", "1 LSB = 0.015625"
**Claims:** C042, C045, C046, C097, C098, C099
**Reason:** `ap_fixed<16,6>` has 6 integer bits (sign included) and **10** fractional bits, not 6.
The documented offline quantisation recipe therefore discards 4 of 10 fractional bits, and the
"±1 LSB" acceptance criterion is 16× too loose. The top-level README is internally inconsistent:
it states the correct 1024.0 scale two lines above the incorrect 31.984375 bound.
**Substitute:** "`ap_fixed<16,6>`: 6 integer bits (including sign), 10 fractional bits. Step
2⁻¹⁰ = 1/1024 = 0.0009765625. Representable range [−32, +31.9990234375]. One LSB = 0.0009765625.
Offline quantisation: `round(w × 1024.0) / 1024.0`." Every occurrence of the 64.0-scale recipe in
source comments must be corrected, not merely removed from the README.
**Tier:** DERIVED (arithmetic from the declared type).

## PR16 — "AXI DMA transaction triggers", "512-bit burst collisions on the DMA stream", and any DMA or AXI4-Stream architecture description
**Claim:** README.md:41, README.md:86 — **no 1A claim ID** (extraction gap, recorded in
`CLAIMS_AUDIT.md` §1C Defects; 1D should not treat the absent ID as an inconsistency)
**Reason:** Neither build's block design contains an `axi_dma` IP or any AXI4-Stream IP. Phase 0
F9: v1 contains `axi_interconnect`, `cnn_accel_top`, `proc_sys_reset`, `smartconnect`,
`zynq_ultra_ps_e`; v2 contains `cnn_accel_top`, `proc_sys_reset`, `smartconnect`, `xlconcat`,
`zynq_ultra_ps_e`. The described architecture does not exist.
**Substitute:** "The HLS IP accesses DDR directly through four AXI4 master ports — `gmem_in`,
`gmem_out`, `gmem_param`, `gmem_bias` — via an AXI SmartConnect to the PS. There is no DMA engine
and no AXI4-Stream interface in the design."
**Tier:** REPORT (`.hwh` IP inventory, HLS interface pragmas).

## PR17 — "Hard PIPO Directives boosted performance from 12 FPS to 18 FPS" / "~12 FPS to ~17 FPS"
**Claims:** C011, C050, C091
**Reason:** A before/after throughput comparison for which neither the before nor the after was
ever measured or synthesised. No HLS report exists for v2 at all.
**Substitute:** "PIPO pragmas were added to `line_buf` and `out_row_buf` to force double-buffering
of the DATAFLOW stages. The performance effect was not measured." If the reasoning is worth
keeping, present it as design rationale, never as a result.
**Tier:** REPORT (the pragma exists in source) + explicit statement that the effect is unmeasured.

## PR18 — "Within thermal envelope (~3.2 W vs 4.9 W TDP)"
**Claim:** C072
**Reason:** The 4.9 W TDP figure appears nowhere in the repository and is uncited. The 3.2 W
figure is a rounded restatement of a vectorless estimate whose breakdown is fabricated (PR6).
**Substitute:** "v2 vectorless total on-chip power estimate: 3.111 W (Medium confidence, no
activity file). No thermal measurement was taken and no device TDP figure is cited from a
datasheet in this repository."
**Tier:** REPORT (the 3.111 W estimate, with its confidence qualifier).

## PR19 — Version banner "v4.6.9" on the v2 header
**Claim:** C082
**Reason:** The same file's changelog runs to v4.6.13 and its version macro reads 0x00040613. The
banner contradicts the file it heads.
**Substitute:** Use the version macro as the single source of truth: "v4.6.13
(`CNN_ACCEL_VERSION 0x00040613`)." Note the macro's `0x13` encodes decimal 13, which is an
inconsistent encoding under its own documented `0x00MMNNPP` scheme; state the scheme or fix it.
**Tier:** REPORT.

## PR20 — "Measured Hardware Throughput", "Post-Implementation", and any measurement word attached to a target
**Claims:** the labelling defect underlying C007, C008, C017–C020, C037, C038, C052–C055, C094,
C096
**Reason:** The source headers honestly label these tables "estimated", "target", and
"synthesis-guided target". Both READMEs reproduce the same numbers with the qualifier stripped and
a measurement word attached. The estimates are not the defect; the relabelling is.
**Substitute:** Preserve the source's own qualifier wherever the number is reproduced. "Design
target (not measured)" for header-derived figures; "Measured" reserved exclusively for the four
screenshots; "Report" for tool output. Where both a target and a real figure exist, print both and
cite the report.
**Tier:** ESTIMATE (targets, labelled as such) / MEASURED / REPORT — never mixed within one row.

## PR21 — "Median Inference Latency ... Std Dev: ±12 ms / ±4 ms" (framing only)
**Claim:** C013 — *partial prohibition; the CPU latency numbers themselves were adjudicated
SUPPORTED and are not prohibited.*
**Reason:** "Median" and "standard deviation" assert a sample population. Two screenshots per
configuration exist. A standard deviation cannot be computed from the recorded evidence, and none
was.
**Substitute:** "Two captures were recorded per configuration. PS-only: 616.6 ms and 625.8 ms
(pre + inference + post), 1.6 FPS both. PS+PL: 215.1 ms and 216.2 ms, 4.5 and 4.6 FPS. Run-to-run
spread is reported as the observed range across the two captures; no statistical distribution was
sampled."
**Tier:** MEASURED (values) + DERIVED (PS-only totals, summed from on-screen components).

## PR22 — "II=1 optimization achieved" and any unverified optimization-completion claim
**Claim:** C093
**Reason:** The source header states in the changelog that Initiation Interval "II=1" was
targeted in v2 (lines 143-145), but no HLS synthesis report exists for v2 to verify whether the
optimization was actually achieved. The claim frames a design goal as a completed result.
**Substitute:** Delete the achievement framing, or restate as a design target: "v2 source sets an
optimization target of II=1 for the convolution loop (`Version_2_0/sources/cnn_accelerator.h:143`).
No synthesis report exists to verify whether this target was met."
**Tier:** REPORT (design intent documented in source) + explicit statement of the verification gap.

---

## PR23 — Describing `ref/fixed_v2.py` (or its outputs) as a model of a real, deployed, or verified system
**Claims:** none yet — prospective. Written in Phase 3C, before the claim appears, because Phase 3
created the artifact that makes it available.
**Reason:** `ref/fixed_v2.py` implements build v2's declared arithmetic (`AP_RND_CONV`/`AP_SAT`
`data_t` and `weight_t`, `accum_t<36,22>`, explicit `prod_t<32,12>`, relu-only pre-clamp gate,
`np.round` offline quantiser) but drives it with **build v1's** weights, layer schedule, and
preprocessing — because no v2 weight set exists in this repository and v2's own driver targets an
incompatible 128→7 software head at 10×10 spatial. No configuration matching `ref/fixed_v2.py` has
ever been synthesised, simulated, or executed. Its fidelity to v2's RTL rests on source reading
alone: no C-simulation, co-simulation, or hardware run exists for v2 to check it against, and
`vitis_hls` is absent from the environment.
**Substitute:** "`ref/fixed_v2.py` is a software model of build v2's fixed-point arithmetic as
declared in `src/v2/cnn_accelerator.h`, exercised on build v1's deployed layer schedule and
weights. It is faithful to v2's declared types by construction and unverified by execution — no
C-simulation, co-simulation, or hardware run exists for build v2. It models no system that has ever
run, and it does not predict v2's behaviour on v2's own intended detection head, which differs
(128→7, computed in software, 10×10 grid) and whose weights are absent from this repository."
**Tier:** REPORT (v2 type declarations, v1 driver layer table) + mandatory statement of both the
execution-verification gap and the head-provenance gap.

## PR24 — Timing any Phase 3 reference model and using it as a CPU baseline, speedup denominator, or performance figure
**Claims:** none yet — prospective. This is the most likely route by which the speedup removed by
PR1 returns.
**Reason:** `ref/float_model.py`, `ref/fixed_v1.py`, and `ref/fixed_v2.py` are bit-accuracy
references, not implementations. They are single-threaded Python/numpy; they use an explicit
tap-ordered accumulation loop chosen to reproduce hardware accumulation order rather than to run
fast; and they execute on a development workstation, not the KV260's ARM PS. Their runtimes measure
the reference harness. Dividing a measured FPGA latency by one of them reconstructs exactly the
error PR1 removed, from a new and equally invalid denominator. **A numpy reference is not a
baseline.**
**Substitute:** Reference-model runtimes may be reported only as harness cost, with the
non-comparability statement attached: "The fixed-point reference model evaluates one 160×160 frame
in ≈26 s (v1 profile) on a development workstation. This is a bit-accuracy harness, not a CPU
implementation of the network, and is not comparable to any hardware latency." No ratio against any
FPGA figure may be formed at any tier.
**Tier:** NONE for any ratio — the ratio is deleted, not restated. MEASURED (harness wall-clock)
only with the non-comparability statement attached.

## PR25 — Phase 3 reference-model outputs presented as accuracy, validation, or evidence of correct detection
**Claims:** none yet — prospective. Extends PR13 to the artifact class Phase 3 created.
**Reason:** Every Phase 3 numerical result derives from a single synthetic vector
(`vectors/input_160x160x3_seed42.npy`, uniform random, fixed seed, explicitly documented as **not**
a calibration set). There is no image set, no labels, no detection metric, and no ground truth
anywhere in this repository. The v1-vs-float and v2-vs-float divergences are numerical properties
of one input, not accuracy. Uniform-random input is additionally *low-energy* for a convolutional
feature extractor relative to natural images, so observed activation ranges do not bound real
operation.
**Substitute:** "Phase 3 measured numerical divergence between a float64 reference and each build's
fixed-point arithmetic on one synthetic input (seed 42): mean absolute error 0.369 (v1) and 0.063
(v2 arithmetic on the same workload). This is a numerical comparison on a single non-representative
vector, not an accuracy evaluation. No accuracy evaluation exists for either build."
**Tier:** DERIVED (arithmetic on committed tensors and a committed vector) + mandatory statement
that the vector is synthetic and non-representative.

---

## Standing Rule

Any number reintroduced into this project must carry a tier and a path to the artifact that
produced it. Any number describing v2 must additionally state that v2 was never executed. If a
number cannot satisfy both, it does not go in.
