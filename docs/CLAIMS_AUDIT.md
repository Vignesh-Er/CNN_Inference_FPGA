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

---

## 1D Evidence Table (all 99 claims)

Tier convention for this table: MEASURED/REPORT/DERIVED/ESTIMATE/NONE as defined in the
standing invariants. For claims about source-code structure (TILE_* defines, typedefs,
version macros), the committed source file itself is treated as a REPORT-tier artifact
(it is a committed, inspectable document, just not a tool-generated one) — this is noted
inline wherever it applies.

| ID | Evidence path:line | Tier | Verdict | What the evidence actually says |
|---|---|---|---|---|
| C001 | (framing claim, no single artifact) | NONE | CONTRADICTED | v1 (built, measured on hardware) and v2 (built, never run) are different systems. The README frames both as a unified current system ("the system... deployed and validated") and specifically frames v2 as current in the "Version 2.0 Update" section immediately following this sentence. Validation is not evidenced for any build; v2 was never deployed. See 1C.1 resolution. |
| C002 | docs/output_images/PS+PL_implementation/*.png; docs/output_images/PS_only_implementation/*.png | MEASURED | CONTRADICTED | Actual measured PS+PL total latency 215.1–216.2 ms (4.5–4.6 FPS) vs PS-only total 616.6–625.8 ms (1.6 FPS) computed from screenshots = ~2.9× real speedup, not 11.66×. See derivation under C015. |
| C003 | hls/cnn_accelerator.h; Version_2_0/sources/cnn_accelerator.h; Report/ (no v2 HLS report exists) | NONE | CONTRADICTED | "18.5 FPS" appears nowhere as measured/synthesized output; only as a hand-computed target sum in header comments (Version_2_0/sources/cnn_accelerator.h:238). No v2 HLS or runtime artifact exists at all (confirmed absent, Phase0 gap #1/#2). |
| C004 | Version_2_0/sources/cnn_accelerator.h:336-337 | REPORT | CONTRADICTED | Under "Version 2.0"/v4.6.13, actual `#define TILE_M 32`, `TILE_N 8` = 256 MACs, not 128. Claim matches only the earlier v1 design (`hls/cnn_accelerator.h:96-97`, TILE_M=16×TILE_N=8=128), which the "Version 2.0 Update" section is not describing. |
| C005 | hls/cnn_accelerator.h:88-90 (v1, only measured build); no csim/cosim log anywhere in repo | NONE | UNSUPPORTED | v1's actual typedefs have no rounding/saturation control (default AP_TRN/AP_WRAP per Phase0 F14); no bit-error-bound verification artifact (csim/cosim log) exists for any build (Phase0 gap #7). "<1 LSB error" guarantee is asserted, never demonstrated. |
| C006 | Report/cnn_accel_top_csynth.rpt:22 (Slack −0.07 ns, target not met) | REPORT | CONTRADICTED | v1: HLS scheduling slack −0.07 ns against the 6.67 ns target means the 150 MHz target was **not met** at HLS level. v2: implemented clock 142.857 MHz per `Version_2_0/report/design_1_wrapper_clock_utilization_routed.rpt:59`, not 150 MHz. See 1C.1 resolution. |
| C007 | (no artifact) | NONE | CONTRADICTED | No synthesis or hardware report states 8.1M cycles / 54 ms as an achieved figure; it is a sum of hand-estimated per-layer cycle counts in header comments (Version_2_0/sources/cnn_accelerator.h:235-238), for the unrun v2 design. Confirms Phase0 F8. |
| C008 | docs/output_images/PS+PL_implementation/*.png | MEASURED | CONTRADICTED | Only measured hardware throughput on record is 4.5-4.6 FPS (v1), not 18.5 FPS. No v2 measurement exists at all. |
| C009 | (no artifact) | NONE | UNSUPPORTED | Per-layer cycle breakdown is a hand-computed target table in comments (Version_2_0/sources/cnn_accelerator.h:235-238), not synthesis or profiling output. No per-layer HLS report exists for v2 (Phase0 gap #1). |
| C010 | hls/cnn_accelerator.h:88 (`ap_fixed<16,6>`); arithmetic check | DERIVED | SUPPORTED | 16 total bits, 6 integer (incl. sign), 10 fractional is the correct decomposition of `ap_fixed<16,6>`; resolution 2^-10=1/1024 is arithmetically correct. However the same source's stated bound "[-32.0, 31.984375]" is wrong for a 10-fractional-bit type (true max = 32 - 2^-10 = 31.9990234375); see C042 for the specific contradiction. |
| C011 | Version_2_0/sources/cnn_accelerator.h (no HLS report for v2 exists) | NONE | UNSUPPORTED | "12 FPS to 18 FPS" improvement claim is narrative only; no before/after synthesis or runtime measurement exists for v2 (Phase0 gap #1/#2). |
| C012 | (no csim/cosim log anywhere in repo) | NONE | UNSUPPORTED | Phase0 gap #7: no C-simulation or co-simulation log exists for either build. Claim of "Built rigorous RTL co-sim verification paths" describes an artifact that does not exist in the repo. |
| C013 | docs/output_images/PS_only_implementation/091723.png + 092107.png | DERIVED (MEASURED inputs) | SUPPORTED | Sum of pre+infer+post from both screenshots: 625.8 ms (7.1+522.6+96.1) and 616.6 ms (9.4+511.5+95.7). Average ≈621.2 ms, close to claimed "630 ms median" (within ~1.5%); both screenshots show FPS 1.6, consistent with claimed 1.59. Reasonably supported, though "median" implies more than 2 samples, which the repo does not have. |
| C014 | docs/output_images/PS+PL_implementation/154949.png + 163143.png | MEASURED | CONTRADICTED | Actual measured totals: 215.1 ms (4.5 FPS) and 216.2 ms (4.6 FPS). Claimed "54 ms / 18.5 FPS" is not what either screenshot shows — off by ~4×. |
| C015 | Derived from C013+C014 real values vs. claimed values | DERIVED | CONTRADICTED | Claimed calculation 630/54=11.66× uses a real-ish numerator (621 ms measured) but a fabricated denominator (54 ms; real FPGA total is 215.1-216.2 ms). Real measured speedup = ~621/215.65 ≈ 2.88×, using the ONLY measured hardware data that exists — and even that compares two different networks (see 1C.2). |
| C016 | Same as C015 | DERIVED | CONTRADICTED | "Nearly 12×" restates the fabricated C015 figure. |
| C017 | Version_2_0/report/design_1_wrapper_utilization_placed.rpt (LUT 22138, 18.90%) | REPORT | CONTRADICTED | Claimed ~43,000/37.0% vs actual post-implementation 22,138/18.90% — off by ~2×. The claimed figure matches the pre-synthesis *target* comment in Version_2_0/sources/cnn_accelerator.h:243 ("LUT: ~42K-44K/117,120 (36-38%)") almost exactly, revealing the README table is a copy of the HLS-era target estimate mislabeled "Post-Implementation." |
| C018 | Version_2_0/report/design_1_wrapper_utilization_placed.rpt (CLB Registers 23362, 9.97%) | REPORT | CONTRADICTED | Claimed ~25,000/11.0% vs actual 23,362/9.97% — close but still copy-matches the target comment (Version_2_0/sources/cnn_accelerator.h:244: "FF: ~25K/234,240 (11%)") rather than the real post-implementation report. |
| C019 | Version_2_0/report/design_1_wrapper_utilization_placed.rpt (Block RAM Tile 52, 36.11%; different unit than "BRAM 23/288") | REPORT | CONTRADICTED | Claimed "BRAM 23/288 (8.0%)" matches the v1 HLS-report BRAM_18K convention (Report/cnn_accel_top_csynth.rpt:76, "Available 288") not the actual v2 Vivado post-place report, which counts 52/144 Block RAM Tiles (36.11%) — a different counting unit and a materially different utilization percentage. |
| C020 | Version_2_0/report/design_1_wrapper_utilization_placed.rpt (DSPs 188, 15.06%) | REPORT | CONTRADICTED | Claimed 270/21.0% vs actual 188/15.06%. Claimed figure matches the target comment (Version_2_0/sources/cnn_accelerator.h:241: "DSP: ~270/1248 (21%)") not the real report. |
| C021 | Same evidence as C020 | REPORT | CONTRADICTED | "21% of the board's capability" repeats the un-realized target DSP percentage; actual is 15.06%. |
| C022 | Version_2_0/report/design_1_wrapper_power_routed.rpt (Total On-Chip Power 3.111W) | REPORT | CONTRADICTED | Claimed total 3.2W is numerically close to actual 3.111W (both REPORT-adjacent), but the breakdown beneath it (C023-C026) does not match the real report's composition at all — see those rows. Total figure is plausible; composition is fabricated. |
| C023 | Version_2_0/report/design_1_wrapper_power_routed.rpt (DSPs 0.030W) | REPORT | CONTRADICTED | Claimed "DSP Array Processing: ~1.8W" vs actual reported 0.030W — off by ~60×. |
| C024 | Version_2_0/report/design_1_wrapper_power_routed.rpt (no separate "BRAM & LUTRAM Toggles" line item at 0.6W; CLB Logic 0.103W total) | REPORT | CONTRADICTED | No line item in the real report matches "0.6W" for BRAM/LUTRAM; closest category (CLB Logic incl. LUT-as-memory) totals 0.103W. |
| C025 | Version_2_0/report/design_1_wrapper_power_routed.rpt (Signals 0.114W; no distinct "DDR AXI Transit" category) | REPORT | CONTRADICTED | Real report has no "DDR AXI Transit" line; closest category (Signals) is 0.114W, not 0.5W. |
| C026 | Version_2_0/report/design_1_wrapper_power_routed.rpt (PS8 alone = 2.419W, not itemized in claim at all) | REPORT | CONTRADICTED | The real report's dominant power consumer, PS8 at 2.419W (78% of total on-chip power), is entirely absent from the claimed breakdown, which invents "Control Logic/Misc: ~0.3W" instead. |
| C027 | (0.054s is fabricated per C007/C014; 3.2W is REPORT-adjacent per C022) | NONE | CONTRADICTED | Energy = power × time; time input (54 ms) is fabricated (real FPGA inference measured at 211.1-211.3 ms, not counting pre/post). No energy measurement exists anywhere in the repo. |
| C028 | (2.1W CPU power has no source anywhere in repo) | NONE | UNSUPPORTED | No artifact states or measures ARM Cortex-A53 power draw; 2.1W is asserted with no citation. |
| C029 | Derived from C027/C028, both unsupported/fabricated inputs | NONE | CONTRADICTED | 87% figure is arithmetic on two numbers, neither of which is evidenced. |
| C030 | Every committed .rpt "Version:" line and both .bit headers (Phase0 0.3) | REPORT | CONTRADICTED | All committed reports and both bitstream headers state tool version 2024.2 (e.g. Report/cnn_accel_top_csynth.rpt:8 "Version: 2024.2 (Build 5238294 on Nov 8 2024)"; both .bit headers "Version=2024.2"). Claimed "Vitis HLS 2023.1, Vivado 2023.1" matches no committed artifact. |
| C031 | Same as C002/C004 | REPORT+MEASURED | CONTRADICTED | Same speedup fabrication (C015) plus same 128-MAC/256-MAC mismatch (C004), now specifically under the "Version 4.6.13" heading. |
| C032 | Version_2_0/sources/cnn_accelerator.h:336-337 | REPORT | CONTRADICTED | Same as C004: actual v2 TILE_M×TILE_N = 32×8 = 256, not 128. |
| C033 | Same evidence as C005 | NONE | UNSUPPORTED | Same as C005. |
| C034 | training/weights/DetHead_w.npy shape (45,128,1,1); pynq/pynqcode.py:89-91 (NUM_ANCHORS=3, ENTRY_PER_ANCHOR=5+NUM_CLASSES=15, DET_CHANNELS=45) | REPORT+DERIVED | CONTRADICTED | The only trained weight file for the detection head has 45 output channels (3-anchor, 10-class multi-anchor head), and the only working runtime driver (pynq/pynqcode.py, used to produce the real measured screenshots) expects 45 channels. Version_2_0/Readme.md's documented topology ("Detection Head (128→7 channels, 1×1, Linear)") describes a single-anchor 7-value head with no corresponding weight file anywhere in the repo. |
| C035 | Same as C034 | REPORT+DERIVED | CONTRADICTED | "Output (10×10×7 tensor)" — real deployed system outputs 20×20×45 (20×20 spatial per pynqcode.py:111 "DetHead... 20, 20, 128, DET_CHANNELS", DET_CHANNELS=45), not 10×10×7. Both spatial resolution and channel count are wrong for the actually-deployed head. |
| C036 | Version_2_0/report/design_1_wrapper_clock_utilization_routed.rpt:59 (clk_pl_0 = 7.000ns = 142.857MHz) | REPORT | CONTRADICTED | v2's actual implemented PL clock is 142.857 MHz, not 150 MHz. |
| C037 | Same as C007 | NONE | CONTRADICTED | Same as C007. |
| C038 | Same as C008 | MEASURED | CONTRADICTED | Same as C008. |
| C039 | Same as C009 | NONE | UNSUPPORTED | Same as C009, tabular form. |
| C040 | Same as C010 (arithmetic portion) | DERIVED | SUPPORTED | Bit decomposition arithmetic is correct. |
| C041 | hls_data.json / ap_fixed<16,6> arithmetic: 2^-10 = 1/1024 | DERIVED | SUPPORTED | Correct for a true 10-fractional-bit reading. |
| C042 | Version_2_0/sources/cnn_accelerator.h:391 vs. arithmetic on C040/C041 | DERIVED | CONTRADICTED | Stated bound [-32.0, 31.984375] is the max for a *6*-fractional-bit reading (32 - 2^-6 = 31.984375); true max for the just-claimed 10-fractional-bit type is 31.9990234375. Confirms Phase0 F10 — this document is internally self-contradictory: it states 1024.0 scale (10 fractional bits) two lines above the wrong 64.0-scale-derived bound. |
| C043 | Version_2_0/sources/cnn_accelerator.h:294 (`AP_RND_CONV`) | REPORT | SUPPORTED | Matches the v2 header's own typedef exactly. Note: v2 was never synthesized/run, so this describes an unverified design choice, not a measured behavior. |
| C044 | Version_2_0/sources/cnn_accelerator.h:294 (`AP_SAT`) | REPORT | SUPPORTED | Same as C043. |
| C045 | Version_2_0/sources/cnn_accelerator.h:31 | REPORT | SUPPORTED | Matches source verbatim. Note: this is the wrong-scale (64.0, per F10) recipe — matching the source doesn't make the recipe correct; see C042/C098. |
| C046 | Version_2_0/sources/cnn_accelerator.h:32 | REPORT | SUPPORTED | Same caveat as C045. |
| C047 | Version_2_0/sources/cnn_accelerator.h (changelog comments v4.1-v4.6.13) | REPORT | CONTRADICTED | 50+ changelog entries do enumerate (REPORT true), but verb is "deployed and synthesized" and the build being described is v2 (never deployed, never synthesized). See 1C.1 resolution. |
| C048 | Version_2_0/sources/cnn_accelerator.h:336-337 | REPORT | CONTRADICTED | Actual v2 TILE_N=8 confirmed, but this doubling narrative ("TILE_N 4→8, 128 MACs") describes the *v1→intermediate* transition; the CURRENT v2 file has TILE_M=32 (not 16), so total MACs is 256, not 128 as stated in the same claim. |
| C049 | Version_2_0/sources/cnn_accelerator.h:75-76 (v1-era comment) hls/cnn_accelerator.h:58-59 | REPORT | SUPPORTED | Both header files describe the same line-buffer restructuring (input_buf[10][10][128]→line_buf[3][10][128]); this is a source-code structural claim, self-consistent across both versions since the technique carried forward unchanged. |
| C050 | No HLS report exists for v2 | NONE | UNSUPPORTED | Same class as C011: FPS-improvement narrative with no synthesis or runtime evidence for v2. |
| C051 | Same as C013+C014 | MEASURED (mixed) | CONTRADICTED | CPU-only figure roughly supported (see C013); FPGA v4.6.13 figure (54ms/18.5FPS) is fabricated — no v2 measurement exists; only v1 was ever measured, at 215-216ms/4.5-4.6FPS. |
| C052 | Same as C017 | REPORT | CONTRADICTED | Same as C017. |
| C053 | Same as C018 | REPORT | CONTRADICTED | Same as C018. |
| C054 | Same as C019 | REPORT | CONTRADICTED | Same as C019. |
| C055 | Same as C020 | REPORT | CONTRADICTED | Same as C020. |
| C056 | Same as C022 | REPORT | CONTRADICTED | Same as C022. |
| C057 | Same as C023-C026 | REPORT | CONTRADICTED | Same as C023-C026 combined. |
| C058 | Same as C027 | NONE | CONTRADICTED | Same as C027. |
| C059 | Same as C028 | NONE | UNSUPPORTED | Same as C028. |
| C060 | Same as C029 | NONE | CONTRADICTED | Same as C029. |
| C061 | Version_2_0/sources/cnn_accelerator.h:336 | REPORT | SUPPORTED | Matches source exactly. |
| C062 | Version_2_0/sources/cnn_accelerator.h:337 | REPORT | CONTRADICTED | Claim literally says "128 total MACs = 32×8" which is arithmetically wrong — 32×8=256, not 128. Same root cause as C004/C032/C048/C087. |
| C063 | Version_2_0/sources/cnn_accelerator.h:339 | REPORT | SUPPORTED | Matches source exactly. |
| C064 | Same as C030 | REPORT | CONTRADICTED | Same as C030. |
| C065 | (no evaluation script, dataset, or methodology anywhere in repo) | NONE | UNSUPPORTED | Phase0 gap #5: no accuracy/mAP evaluation methodology exists. Numbers are asserted with no reproducible source. |
| C066 | Same as C065 | NONE | UNSUPPORTED | Comparative claim built on the same unsupported numbers. |
| C067 | Same as C015 | DERIVED | CONTRADICTED | Restates fabricated speedup. |
| C068 | Same as C029 | NONE | CONTRADICTED | Restates fabricated energy figures. |
| C069 | Same as C012 | NONE | UNSUPPORTED | Restates unsupported bit-exactness claim. |
| C070 | Version_2_0/sources/cnn_accelerator.h changelog | REPORT | UNSUPPORTED | Asserts a *validation state* ("production-hardened") with zero validation artifacts (no csim/cosim log, no v2 synthesis report, no accuracy evaluation). Changelog entries exist (true); readiness statement is unsupported. See 1C.1 resolution. |
| C071 | Same as C017-C020 | REPORT | CONTRADICTED | "Low resource utilization" cites the same fabricated target-table percentages, not the real (also fairly low, but different) utilization report numbers. |
| C072 | Version_2_0/report/design_1_wrapper_power_routed.rpt (3.111W); KV260 TDP figure unsourced | REPORT (partial) | UNSUPPORTED | 4.9W TDP figure appears nowhere in the repo (external spec, uncited); ~3.2W claim is close to the real 3.111W total by coincidence (see C022) but the underlying breakdown is fabricated. |
| C073 | hls/cnn_accelerator.h:2 | REPORT | SUPPORTED | Matches source banner text verbatim; v1 header has no CNN_ACCEL_VERSION macro to check this against, so no internal contradiction is possible here (unlike C082/C090). |
| C074 | hls/cnn_accelerator.h:4; Report/cnn_accel_top_csynth.rpt:23 (target 6.67ns) | REPORT | SUPPORTED | Matches the HLS target clock constraint used in the v1 synthesis run. |
| C075 | hls/cnn_accelerator.h:7 + :96-97 (TILE_M=16, TILE_N=8) | REPORT | SUPPORTED | Self-consistent within the v1 file: banner matches actual defines. |
| C076 | hls/cnn_accelerator.h:96 | REPORT | SUPPORTED | Matches source exactly. |
| C077 | hls/cnn_accelerator.h:97 | REPORT | SUPPORTED | Matches source exactly. |
| C078 | hls/cnn_accelerator.h:99 | REPORT | SUPPORTED | Matches source exactly. |
| C079 | hls/cnn_accelerator.h:116 (computed TILE_C_PAD = TILE_C+2*PADDING_MAX = 8+2 = 10) | DERIVED | SUPPORTED | Arithmetic is correct given TILE_C=8, PADDING_MAX=1. |
| C080 | hls/cnn_accelerator.h:48 | REPORT | SUPPORTED | Matches v1's own changelog narrative (TILE_N 4→8 producing the v1 128-MAC design); consistent with C075-C078. |
| C081 | hls/cnn_accelerator.h:72-76 (target estimate, not a synthesis report) | ESTIMATE | SUPPORTED | v1 header honestly labels this "Resource budget (estimated, v4.6)" — ESTIMATE tier by source's own admission. Actual v1 synthesis shows DSP 138 (~140 estimate, 1.4% error), BRAM 16 (~24 estimate, 33% lower), LUT 39,579 (~35K estimate, 13% over), FF 20,124 (~17K estimate, 18% over). Pre-synthesis estimates in the 13–33% range are normal; the tier correctly identifies them as estimates. See 1C.1 resolution. |
| C082 | Version_2_0/sources/cnn_accelerator.h:2 | REPORT | CONTRADICTED | Banner says v4.6.9, but the same file's changelog narrates all the way to v4.6.13 (line 218+) and the version macro (line 379) reads 0x00040613 = v4.6.13. Internal inconsistency within one file. |
| C083 | Version_2_0/sources/cnn_accelerator.h:336 | REPORT | SUPPORTED | Matches source exactly. |
| C084 | Version_2_0/sources/cnn_accelerator.h:337 | REPORT | SUPPORTED | Matches source exactly. |
| C085 | Version_2_0/sources/cnn_accelerator.h:339 | REPORT | SUPPORTED | Matches source exactly. |
| C086 | Version_2_0/sources/cnn_accelerator.h:356 (computed TILE_C_PAD = 32+2 = 34) | DERIVED | SUPPORTED | Arithmetic is correct given TILE_C=32, PADDING_MAX=1. |
| C087 | Version_2_0/sources/cnn_accelerator.h:7 vs. :336-337 | REPORT | CONTRADICTED | Banner text is stale v1 prose left in the v2 file; contradicts the file's own #defines 329 lines later. Same root cause as C004/C032/C048/C062. |
| C088 | Version_2_0/sources/cnn_accelerator.h:294 | REPORT | SUPPORTED | Matches source exactly. |
| C089 | Version_2_0/sources/cnn_accelerator.h:300 (actual: `ap_fixed<36, 22, AP_TRN, AP_SAT>`) | REPORT | CONTRADICTED | Claim in phase1a extraction states `<32,20>`, but that is v1's accum_t (hls/cnn_accelerator.h:90); v2's actual accum_t is `<36,22>`. This claim ID was miscategorized in 1A — flagging as a 1A defect: C089 conflated the v1 and v2 accum_t values. The v2 file's real accum_t (36,22) is what Version_2_0/Readme.md:293 also states, so Readme.md and source agree; only the 1A table entry (paraphrasing an intermediate changelog line, not the current typedef) is the mismatch. |
| C090 | Version_2_0/sources/cnn_accelerator.h:379 | REPORT | SUPPORTED | Matches source exactly (macro value correctly decodes to v4.6.13 under the file's own MM/NN/PP convention, distinct from the stale C082 banner). |
| C091 | Same as C011/C050 | NONE | UNSUPPORTED | Same FPS-improvement narrative, no v2 synthesis/runtime evidence. |
| C092 | Version_2_0/sources/cnn_accelerator.h:336,339 | REPORT | SUPPORTED | Matches source exactly (both TILE_C and TILE_M increases are real, present in the current #defines). |
| C093 | Version_2_0/sources/cnn_accelerator.h:143-145 (changelog narrative, no report to verify II=1 achieved) | REPORT (narrative only) | UNSUPPORTED | Structural claim about the source is accurate as a description of intent, but "II=1" achievement is never confirmed by any synthesis report for v2 (none exists). |
| C094 | Version_2_0/sources/cnn_accelerator.h:159-165 (explicitly labeled "Target post-fix latency profile") | ESTIMATE | SUPPORTED | Source itself labels this a "Target," which is an honest ESTIMATE-tier disclosure — supported as what it actually is (a target, not a result). Problem is entirely downstream: both READMEs later present this same arithmetic as "Measured Hardware Throughput" (C008/C038), stripping the "target" qualifier. The header comment itself is not the violation; the README's re-labeling is (see C007/C008). |
| C095 | Version_2_0/sources/cnn_accelerator.h:234-238 ("Verified 10 FPS budget") | NONE | CONTRADICTED | The word "Verified" is the specific problem: no verification artifact (HLS report, csim log) exists for v2 to verify anything against. This is a sum of target estimates presented with a false claim of verification. |
| C096 | Version_2_0/sources/cnn_accelerator.h:240-244 (explicitly labeled "synthesis-guided target") | ESTIMATE | SUPPORTED | Same pattern as C094 — honestly labeled as a target in the source; the dishonesty is introduced later when the READMEs strip the "target" qualifier and call it "Post-Implementation" (see C017-C020/C052-C055). The header comment itself is correctly tiered ESTIMATE. |
| C097 | Version_2_0/sources/cnn_accelerator.h:391 | REPORT | CONTRADICTED | Same as C042 — this is the source location of the wrong-scale bound. |
| C098 | Version_2_0/sources/cnn_accelerator.h:392 | REPORT | CONTRADICTED | "Scale factor = 64.0 (2^6 fractional bits)" directly contradicts the file's own data_t definition of 10 fractional bits (scale 1024.0) stated in the corresponding README sections (C041) and implied by `ap_fixed<16,6>` (6 integer bits leaves 10 fractional, not 6). Root cause of C042/C097/C010's internal inconsistency. |
| C099 | Version_2_0/sources/cnn_accelerator.h:416 | REPORT | CONTRADICTED | "1/64 = 0.015625" LSB tolerance is the wrong-scale value; true 1-LSB tolerance for a 10-fractional-bit type is 1/1024 = 0.0009765625, 16× tighter. Same root cause as C042/C097/C098. |

---

## 1D Verdict Tally

- SUPPORTED: 29
- CONTRADICTED: 54
- UNSUPPORTED: 16

**Total: 99 claims (100% coverage).** Five claims were resolved from CONTESTED state: C001→CONTRADICTED, C006→CONTRADICTED, C047→CONTRADICTED, C070→UNSUPPORTED, C081→SUPPORTED.
