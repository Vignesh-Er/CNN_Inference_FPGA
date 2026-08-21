# Phase 1 — Contested Claims (self-contained)

This file is self-contained. Segment 1C should need only this file plus logs/phase0.md.
All artifact excerpts needed to decide each item are inlined below — no other file should
need to be opened. 5 claims are contested (CT1-CT4, covering C001, C006, C047, C070, C081).

Background established without dispute in Phase 0 / Phase 1B (not contested, just context):
- Two structurally distinct builds exist: v1 (bitstream 2026-02-17, HLS-synthesized, measured
  on real hardware — 4 screenshots, 4.5-4.6 FPS PS+PL / 1.6 FPS PS-only) and v2 (bitstream
  2026-03-14, Vivado-implemented but with NO HLS synthesis report and NO runtime measurement
  of any kind).
- Both top-level README.md and Version_2_0/Readme.md present numbers under headings like
  "Version 2.0 Update" / "Version 4.6.13" / "Measured Hardware Throughput: 18.5 FPS" that
  trace to hand-computed target-cycle arithmetic in Version_2_0/sources/cnn_accelerator.h
  comments, not to any synthesis or runtime artifact for v2. The word "Measured" in these
  README sections is not supported by anything in the repo for v2.
- The only real measured hardware numbers in the entire repo are the 4 screenshots (v1):
  PS-only 1.6 FPS (two captures: 7.1/522.6/96.1ms and 9.4/511.5/95.7ms), PS+PL 4.5-4.6 FPS
  (two captures: 2.3/211.1/1.7/215.1ms and 3.2/211.3/1.7/216.2ms).

---

## CT1 (claim C001)

**Claim as written:** README.md:11 — "This project presents the design, implementation,
optimization, and validation of a hardware-accelerated Convolutional Neural Network (CNN)
inference system deployed on the AMD Xilinx Kria KV260 Vision AI Starter Kit."

**Why contested:** This sentence is the opening framing of the entire README and implicitly
refers to "the system" as a single, unified, present-tense entity — "is deployed," "is
validated." But the repo contains two builds with radically different evidentiary status:
v1 was built, deployed, and measured (4 screenshots exist); v2 was built (bitstream compiles,
Vivado implementation reports exist, timing closed) but never deployed or measured — no
photograph, log, or number anywhere in the repo shows v2 running on the KV260. The README
does not disambiguate which build this framing sentence describes; the "Version 2.0 Update"
paragraph immediately below (line 22) implies the document is describing V2.0 as current,
yet every specific performance number that follows (54ms, 18.5FPS, resource utilization,
power) either doesn't match any v2 artifact or has no v2 artifact behind it at all (see
Phase 1B verdicts on C002-C029, mostly CONTRADICTED/UNSUPPORTED for v2-labeled claims).

**Question for 1C:** Is "validation... deployed" defensible as a claim about the project
as a whole (i.e., true of v1, and the README is just imprecise about which build), or is it
a claim about "the system" (singular, current, V2.0) that is false because V2.0 was never
deployed or validated? This determines whether C001 gets marked CONTRADICTED (if read as a
V2.0 claim) or SUPPORTED-with-scope-correction (if read as a general project claim that
should be rescoped to v1 explicitly).

---

## CT2 (claim C006, and by extension C036/C074 which cite the same underlying gap)

**Claim as written:** README.md:50 / Version_2_0/Readme.md:90 — "Clock Frequency: 150 MHz."
hls/cnn_accelerator.h:4 — "Clock: ~150 MHz (6.67 ns, 20% uncertainty margin)."

**Evidence for v1:** Report/cnn_accel_top_csynth.rpt:23 (HLS synthesis report, dated Tue Feb
17 18:57:28 2026):
```
+ Timing:
    * Summary:
    +--------+---------+----------+------------+
    |  Clock |  Target | Estimated| Uncertainty|
    +--------+---------+----------+------------+
    |ap_clk  |  6.67 ns|  5.409 ns|     1.33 ns|
    +--------+---------+----------+------------+
```
6.67 ns = 149.925 MHz ≈ 150 MHz. This is the HLS-level clock **target**, confirmed used in
the synthesis run. There is no separate Vivado implementation timing-closure report for the
v1 build anywhere in the repo (only `vivado/design_1_wrapper.bit` and `.hwh` exist for v1 —
no `report/` folder alongside them, unlike v2 which has a full `Version_2_0/report/` tree).
So for v1, we know the HLS tool was *told* to target 150 MHz and that HLS's own
scheduling-level slack estimate suggested it was achievable (5.409 ns < 6.67 ns target), but
we have no artifact confirming the actual Vivado-implemented v1 bitstream achieved timing
closure at 150 MHz specifically — no WNS/TNS numbers, no "All user specified timing
constraints are met" statement, nothing, for the v1 Vivado build.

**Evidence for v2 (for contrast, not itself contested — already resolved CONTRADICTED in
1B via C036):** `Version_2_0/report/design_1_wrapper_clock_utilization_routed.rpt:59`:
```
| g0 | src0 | BUFG_PS/O | None | BUFG_PS_X0Y80 | X0Y3 | X1Y1 | | | 9 | 26027 | 0 | 7.000 | clk_pl_0 | ...
```
7.000 ns = 142.857 MHz — v2's real implemented clock, not 150 MHz. This one is decisively
CONTRADICTED already (1B verdict stands); it's inlined here only as contrast for judging v1.

**Question for 1C:** For v1 specifically (the build that was actually measured on hardware),
is "Clock Frequency: 150 MHz" SUPPORTED (HLS target + favorable HLS-level slack estimate is
enough to state this as fact) or does the claim need a qualifier ("HLS target of 150 MHz;
actual implemented PL clock frequency was not independently confirmed by a Vivado timing
report in this repo") because no Vivado timing-closure artifact exists for v1 at all? This
matters because the measured screenshots (211ms FPGA inference) are the only real-world
anchor we have, and whether that number is consistent with "150 MHz achieved" or not depends
on knowing the true implemented clock, which for v1 is technically unconfirmed.

---

## CT3 (claims C047 and C070 — same evidentiary-standard question)

**Claim as written:**
- Version_2_0/Readme.md:152 — "The convolution accelerator was fully deployed and
  synthesized utilizing exactly **50+ recorded optimization passes** across its development
  lifespan (v4.0 → v4.6.13)."
- Version_2_0/Readme.md:388 — "✅ **Production-hardened implementation** with 50+
  optimizations (v4.6.13)"

**Evidence:** `Version_2_0/sources/cnn_accelerator.h` contains an extensive, itemized
changelog in its header comments spanning v4.1 through v4.6.13 (lines 53-232 in the file).
A representative sample (not exhaustive — the full changelog is much longer):
```
// v4.1 hardware safety fixes:
//   1. Hard guard: in_channels clamped to MAX_CONV_IN_CH
//   2. Hard guard: out_channels clamped to MAX_OUT_CH
//   ... (9 items total in v4.1)
// v4.3 performance improvements:
//   10. MAC parallelism doubled: TILE_N 4->8 (128 MACs, 10% DSP)
//   ... (4 items, #10-13)
// v4.5 architectural optimizations:
//   14-18 (5 items)
// v4.6 pipeline & burst optimizations:
//   19-25 (7 items)
// v4.6.1 through v4.6.13: further itemized fixes tagged P0-A through P3-B, S0 through S8,
//   R1-A through R4-D, A1-C3, Fix1 through Fix13, GAP-1, tallying well past 50 distinct
//   named items by the file's own count.
```
Counting every named/numbered item across the full comment block plausibly exceeds 50 — the
number itself is not obviously fabricated as a *count of comment-log entries*.

**However:** Phase 0 gap inventory (item #7, confirmed absent) established that **no
C-simulation or co-simulation log exists anywhere in the repo for either build**, and no
HLS synthesis report exists for v2 at all (gap #1). So while 50+ *optimizations are
described in comments*, there is no artifact confirming that any of them were actually
tested, that they behave as the comment claims, or even that the v2 design (which contains
all these described optimizations) ever successfully completed C-simulation. "Production-
hardened" specifically implies a level of validation that the repo has no evidence for.

**Question for 1C:** Is "50+ recorded optimization passes" SUPPORTED (the header comments
do enumerate 50+ named items — "recorded" is literally true) even though "production-
hardened" is a much stronger claim with zero validation evidence behind it? Should these two
claims (C047 "recorded," C070 "production-hardened") receive different verdicts even though
they cite the same underlying evidence, because they assert different things (existence of
comments vs. validated readiness)?

---

## CT4 (claim C081)

**Claim as written:** hls/cnn_accelerator.h:72-76 (v1 header, self-labeled as an estimate):
```
// Resource budget (estimated, v4.6):
//   DSP:  ~140 / 1248  (11%) — 128 MAC DSPs + control DSPs
//   BRAM: ~24 / 288    (8%)  — LUTRAM weights, PIPO line buf, AXI adapters
//   LUT:  ~35K / 117K  (30%) — includes ~6K LUTRAM for weight cache
//   FF:   ~17K / 234K  (7%)
```

**Evidence (actual v1 HLS synthesis result):** Report/cnn_accel_top_csynth.rpt:74 (dated
Tue Feb 17 18:57:28 2026, the real synthesis run for this exact design):
```
|Total            |       16|   138|   20124|   39579|    0|
```
(columns: BRAM_18K | DSP | FF | LUT | URAM)

Comparison:
| Resource | Estimated (header) | Actual (HLS report) | Delta |
|---|---|---|---|
| DSP | ~140 | 138 | -1.4% (very close) |
| BRAM | ~24 | 16 | -33% (estimate overshoots) |
| LUT | ~35K | 39,579 | +13.1% (estimate undershoots) |
| FF | ~17K | 20,124 | +18.4% (estimate undershoots) |

**Question for 1C:** The header explicitly labels this table "estimated," which is honest
disclosure — this is not a claim of measured fact. DSP estimate is excellent (within 1.4%).
BRAM, LUT, and FF estimates are all off by 13-33%, in inconsistent directions (BRAM
overestimated, LUT/FF underestimated). Given the source's own honest "estimated" labeling,
should this claim be marked SUPPORTED (correctly labeled as an estimate, and the estimate is
in the right ballpark for a pre-synthesis guess), or does the 13-33% miss on 3 of 4 metrics
warrant CONTRADICTED (the specific numbers given don't hold up against the real synthesis
result, regardless of the "estimated" label)? This is a judgment call about how much
numerical slop an honestly-labeled ESTIMATE tier is allowed before it becomes materially
wrong.

---

## Instructions for 1C on these 4 items

For each of CT1-CT4, assign a final verdict (SUPPORTED / CONTRADICTED / UNSUPPORTED, or a
qualified variant if the claim needs rescoping rather than a binary verdict) and state
reasoning in 1-2 lines, per the phase instructions. Where a claim is true of one build and
false of the other (this applies most directly to CT1 and CT2), say which build explicitly.
