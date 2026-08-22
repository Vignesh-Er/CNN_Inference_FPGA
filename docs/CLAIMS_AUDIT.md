# Claims Audit

Adjudication of every assertion made by the source project against the artifacts that exist.
Segment 1C section (verdicts, reasoning, and the baseline decision). The full per-claim
evidence table is merged beneath this section in Segment 1D.

Tier convention (standing invariant): MEASURED / REPORT / DERIVED / ESTIMATE / NONE.
A number without a tier is a defect.

Two builds exist and are never interchangeable:
- **v1** — bitstream 2026-02-17 21:15:53. HLS-synthesized (`Report/*.rpt`, Feb 17), implemented,
  and **run on hardware**. All four screenshots are v1. TILE_M=16, TILE_N=8, TILE_C=8.
- **v2** — bitstream 2026-03-14 22:09:37. Vivado-implemented (`Version_2_0/report/*`, Mar 14),
  timing closed. **Never run.** No HLS synthesis report, no runtime measurement of any kind.
  TILE_M=32, TILE_N=8, TILE_C=32.

The project's central documentation failure is that both READMEs narrate a v1-measured,
v2-never-run project as though it were one continuously-validated system.

---

## 1C.1 Resolution of Contested Claims

Five claim IDs were carried into adjudication (C001, C006, C047, C070, C081). All five are
resolved. Contested count after 1C: **zero**.

### C001 — "design, implementation, optimization, and validation of a hardware-accelerated CNN inference system deployed on the AMD Xilinx Kria KV260" (README.md:11)

**Verdict: CONTRADICTED.**

The sentence asserts four things; they do not share an evidentiary status. *Design*,
*implementation*, and *optimization* are supportable for both builds. *Deployed* is supportable
for **v1 only** — v2 has no runtime artifact of any kind, and the paragraph immediately below
this sentence (README.md:22, "Version 2.0 Update") frames v2 as the current subject. *Validation*
is supportable for **neither build**: Phase 0 gap #7 confirms no C-simulation or co-simulation
log exists for either build, and gap #5 confirms no accuracy or evaluation methodology exists.
A system that produced on-screen detections has been *demonstrated*, not *validated* — validation
requires comparison against a reference, and no such comparison is recorded anywhere in the repo.

**Substitute (permitted):** "Design, implementation, and hardware demonstration of a CNN inference
accelerator on the Kria KV260. Build v1 was demonstrated on hardware; build v2 was implemented
and timing-closed but never run." — MEASURED (v1 demonstration) + REPORT (v2 implementation).

### C006 — "Clock Frequency: 150 MHz" (README.md:50, Version_2_0/Readme.md:90)

**Verdict: CONTRADICTED, for both builds, for different reasons.**

*For v2:* `Version_2_0/report/design_1_wrapper_clock_utilization_routed.rpt:59` gives clk_pl_0 a
period of 7.000 ns = **142.857 MHz**. Not 150 MHz. Report-confirmed, decisive.

*For v1:* 6.67 ns / 150 MHz was the HLS compile **target**, and 1B's contested writeup quoted the
top-level "Estimated 5.409 ns" summary as though that settled it. It does not. Phase 0 F7 already
resolved this exact question: `Report/csynth.rpt:22` shows **Slack −0.07 ns** for `cnn_accel_top`
in the hierarchical timing column, i.e. HLS scheduling did **not** meet the 6.67 ns target. Phase 0
explicitly recorded that the hierarchical slack column, not the top-level clock estimate, is the
figure that reflects real scheduling violations. So for v1, 150 MHz is not merely unconfirmed at
implementation level (no v1 Vivado timing report exists at all) — the one v1 timing artifact that
does exist shows the target was missed. Stating 150 MHz as achieved fact for v1 is contradicted by
v1's own synthesis report.

**Substitute (permitted):** "v1: HLS compile target 6.67 ns (150 MHz); HLS scheduling slack
−0.07 ns, target not met (REPORT, `Report/csynth.rpt:22`). No implementation-level timing report
exists for v1. v2: implemented PL clock 142.857 MHz, worst slack +0.063 ns, timing met (REPORT)."

### C047 — "fully deployed and synthesized utilizing exactly 50+ recorded optimization passes" (Version_2_0/Readme.md:152)

**Verdict: CONTRADICTED as written.**

The count survives; the framing does not. `Version_2_0/sources/cnn_accelerator.h` does enumerate
50+ distinct numbered/tagged changelog entries across v4.1–v4.6.13 — as a count of *recorded
changelog items* the number is honest (REPORT tier). But the sentence's verbs assert that the
accelerator "was fully deployed and synthesized," and this sentence sits in the v2 README
describing the v2 design: v2 has **no synthesis report** (Phase 0 gap #1) and **no runtime
evidence** (gap #2). Neither verb holds for the build being described. Separately, "optimization
passes" implies verified improvements; no test artifact confirms any single one behaves as its
comment claims.

**Substitute (permitted):** "The v2 source header records 50+ numbered design changes in its
changelog (REPORT, `Version_2_0/sources/cnn_accelerator.h`). None carry test or synthesis evidence
in this repository."

### C070 — "Production-hardened implementation with 50+ optimizations (v4.6.13)" (Version_2_0/Readme.md:388)

**Verdict: UNSUPPORTED.**

Distinct from C047 and correctly given a different verdict, because it asserts a different thing.
C047 asserts that changelog entries exist (true). C070 asserts a *validation state* —
"production-hardened" is a claim about readiness, robustness, and testing. The repo contains zero
verification artifacts: no csim log, no cosim log, no accuracy evaluation, no v2 synthesis report,
and the only committed testbench (`hls/tb_convolution.cpp`) targets a 128→10 classification head
that neither build deploys. There is nothing to support the claim and nothing to contradict it
either — hence UNSUPPORTED rather than CONTRADICTED.

**Substitute (permitted):** Delete. If a readiness statement is wanted: "The design includes
runtime bounds-checking guards and documented failure modes; it has not been functionally verified
against a reference implementation in this repository." — REPORT (guards exist in source) + an
explicit statement of the verification gap.

### C081 — v1 resource budget "estimated": DSP ~140, BRAM ~24, LUT ~35K, FF ~17K (hls/cnn_accelerator.h:72-76)

**Verdict: SUPPORTED (as an ESTIMATE).**

The source labels this table "Resource budget (estimated, v4.6)" — an honest, correctly-tiered
disclosure. Against the real v1 synthesis result (`Report/cnn_accel_top_csynth.rpt:74`: BRAM 16,
DSP 138, FF 20,124, LUT 39,579), the estimate lands within 1.4% on DSP and 13–33% on the other
three. That is an ordinary pre-synthesis budget, and holding it to measurement-grade accuracy
would make the ESTIMATE tier meaningless — the tier exists precisely so that stated-assumption
numbers can be published honestly.

**The defect in this project has never been the existence of estimates.** It is the systematic
re-labeling of estimates as measurements downstream: the same target tables that are honestly
marked "estimated" / "target" / "synthesis-guided target" in the source headers reappear in both
READMEs under the headings "Post-Implementation" and "Measured Hardware Throughput" with the
qualifier stripped (see C017–C020, C052–C055, C094, C096). The header comment is not the
violation; the README's promotion of it to measured fact is.

**Substitute (permitted):** Keep, verbatim, with its "estimated" label intact, and cite the actual
synthesis figures alongside it wherever they exist — REPORT beats ESTIMATE whenever both are
available.

---

## 1C.2 The Baseline Question — Decision

**Decision: this project has no headline speedup result, and must not publish one. It has a
headline implementation-and-analysis result. The comparison as constructed is void.**

### What the published comparison actually compares

The PS-only path runs **YOLOv3-Tiny at 416×416** through `cv2.dnn` on the Cortex-A53
(`pynq/pynq_ps_only.py:18,80`). The PS+PL path runs a **custom 4-layer CNN at 160×160** with a
3-anchor, 45-channel detection head (`pynq/pynqcode.py:89-91,104-114`). These differ in network
topology, parameter count, input resolution, class vocabulary, and task definition. Input pixel
count alone differs by 416²/160² = **6.76×** (DERIVED).

### What it establishes

Nothing about accelerator efficiency. A ratio between two different networks solving two different
problems at two different resolutions is not a speedup — it is the observation that a small network
runs faster than a large one, which requires no FPGA to demonstrate. The measured ratio
(625.8 ms and 616.6 ms PS-only vs 215.1 ms and 216.2 ms PS+PL → **2.85–2.91×**, DERIVED from
MEASURED) is real arithmetic on real measurements and still establishes nothing, because the
numerator and denominator describe different workloads. The published 11.66× is worse still: it
divides a roughly-real CPU figure by a **fabricated** 54 ms FPGA figure that no artifact supports
and that the measurements contradict by a factor of ~4.

### What a valid comparison would require

The same network, same weights, same input resolution, same pre/post-processing, run twice on the
same board in the same thermal state — once with convolution and pooling executing on the A53, once
with them offloaded to PL — over N repetitions with reported variance. None of that exists, and
**it cannot now be produced: the board is damaged and unavailable.** This is a permanent, structural
limitation of the project and must be stated as such rather than worked around.

### What remains defensible with no board

1. **The v1 accelerator's absolute measured performance**, stated as an absolute and never as a
   ratio: 211.1 ms and 211.3 ms in-accelerator, 215.1 ms and 216.2 ms end-to-end, 4.5 and 4.6 FPS,
   across two captures, on the custom 160×160 network. MEASURED. Always report both captures and
   their spread; never one as canonical.
2. **The PS-only YOLOv3-Tiny figures** as an absolute record of a separate CPU workload:
   616.6 ms and 625.8 ms total, 1.6 FPS. MEASURED. Reported as a different pipeline, not a baseline.
3. **The v2 implementation results** — 142.857 MHz, +0.063 ns worst slack, 0 routing errors,
   22,138 LUT / 23,362 FF / 52 BRAM tiles / 16 URAM / 188 DSP, 3.111 W vectorless. REPORT. Always
   labeled as an implemented-but-never-executed build.
4. **The root-cause analysis of the 211 ms** — see below. This is the project's strongest asset.

A cross-pipeline throughput observation may be reported *only* if it is labeled a comparison
between two different detection pipelines, carries the network/resolution mismatch inline in the
same sentence, and is never called a speedup, an acceleration factor, or an improvement.

### Why the 211 ms is the real result

`Report/csynth.rpt:193-216` shows that **every** M_AXI port in the v1 build failed burst widening:
"Could not widen since type i16 size is greater than or equal to the max_widen_bitwidth threshold
of 0" appears on all four masters (`gmem_in`, `gmem_out`, `gmem_param`, `gmem_bias`), and two
accesses fail burst inference outright — `LB_Load_Col` and `Load_TileN`, both "Access call is in
the conditional branch." The design moved data 16 bits at a time on a 128-bit-capable interconnect.
That is a report-backed, first-order explanation for a memory-bound 211 ms, and it is a genuinely
substantive engineering finding: a measured latency, a synthesis report explaining it, and a
specific identifiable cause. A project that reports this honestly is more credible than one
claiming an unsupported 11.66×.

---

## 1C.3 Prohibited Claims

See `docs/CLAIMS_PROHIBITED.md`. Every prohibition carries a substitute and a tier; a prohibition
without a substitute will be violated by whoever next writes the README.

---

## 1C.4 Strongest Defensible Position

This project implements a fixed-point CNN inference accelerator in Vitis HLS 2024.2 and deploys it
on a Kria KV260 (xck26-sfvc784-2LV-c). Two builds exist. Build v1 (bitstream 2026-02-17) was
synthesized, implemented, and run on hardware: it executes a 4-layer 160×160 convolutional detector
with a 3-anchor detection head at 4.5–4.6 FPS, 211.1–211.3 ms in the accelerator and 215.1–216.2 ms
end-to-end, across two captures. Build v2 (bitstream 2026-03-14) raises tiling from TILE_M=16/
TILE_C=8 to 32/32, closes timing at 142.857 MHz with +0.063 ns worst slack and zero routing errors,
and uses 22,138 LUT, 23,362 FF, 52 BRAM tiles, 16 URAM, and 188 DSP. Build v2 was never executed;
no throughput figure exists for it.

The accelerator is a conventional input-stationary tiled convolution engine with a line-buffer
datapath and four AXI4 master ports — standard HLS practice throughout. Its measured latency is
memory-bound, and the v1 synthesis report says why: burst widening is disabled on every master port
(16-bit transfers, max_widen_bitwidth 0) and burst inference fails on two access paths. That
root-cause analysis, tied to a measured number, is the result this project can defend.

*(181 words)*

---

## 1C Defects Found

- **1B contested-file framing defect (CT2/C006).** The CT2 writeup presented `Estimated 5.409 ns`
  from the top-level HLS timing summary as the operative v1 timing fact and framed the question as
  "is an HLS target enough to assert 150 MHz." It omitted the decisive artifact, which Phase 0 F7
  had already resolved: `Report/csynth.rpt:22` shows Slack **−0.07 ns** for `cnn_accel_top`, i.e.
  the 150 MHz target was **not met** at HLS scheduling level. Phase 0 explicitly recorded that this
  hierarchical column, not the top-level estimate, is the one reflecting real violations. An
  adjudicator relying on the contested file alone would have reached the wrong verdict. Not an
  inlining omission (the fact was in phase0.md, which 1C is permitted to read), but a materially
  misleading framing.
- **1A extraction gap (no claim ID).** The AXI DMA / AXI4-Stream architecture assertions at
  `README.md:41` ("AXI DMA transaction triggers") and `README.md:86` ("512-bit burst collisions on
  the DMA stream") were never extracted into the 1A claim table, so they carry no C-ID. Phase 0
  §0.3 and F9 establish that **neither** build's `.hwh` contains any `axi_dma` or AXI4-Stream IP.
  These are prohibited below as **PR16**, without a C-ID, and flagged here so the 1D cross-check
  does not treat the missing ID as an inconsistency.
- **C089 (self-flagged by 1B).** The 1A entry paraphrased an intermediate changelog line
  (`accum_t <48,24>→<32,20>`) rather than the v2 file's actual current typedef
  (`ap_fixed<36,22,AP_TRN,AP_SAT>`, line 300). Corrected in the 1B table; no further action.
