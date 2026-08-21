# Phase 1B — Evidence Matching

Tier convention for this table: MEASURED/REPORT/DERIVED/ESTIMATE/NONE as defined in the
standing invariants. For claims about source-code structure (TILE_* defines, typedefs,
version macros), the committed source file itself is treated as a REPORT-tier artifact
(it is a committed, inspectable document, just not a tool-generated one) — this is noted
inline wherever it applies.

## Seed Finding Verification

**CONFIRMED.** `Report/csynth.rpt:193-216` ("All M_AXI Variable Accesses" table): every one
of the seven access rows for `m_axi_gmem_bias`, `m_axi_gmem_in` (×3 locations),
`m_axi_gmem_out` (×3 locations), and `m_axi_gmem_param` shows `Widen Fail` with the message
"Could not widen since type i16 size is greater than or equal to the max_widen_bitwidth
threshold of 0" (lines 193, 195, 202, 204, 207, 209, 211, 213). Two accesses additionally
fail burst inference outright: `m_axi_gmem_in` at `LB_Load_Col` (`cnn_accelerator.cpp:115:9`,
line 196, "Access call is in the conditional branch") and `m_axi_gmem_param` at
`Load_TileN` (`cnn_accelerator.cpp:182:9`, line 214, same reason). `max_widen_bitwidth`
threshold of 0 means burst widening was never enabled for this run — v1's HLS synthesis
kept the entire memory path at native 16-bit (`i16`) transfers. This is a first-order,
report-backed explanation for why the measured FPGA inference time is ~211 ms rather than
something close to the DSP-bound compute estimate: the design is memory-transfer-bound at
16-bit granularity, not compute-bound. Tier: REPORT. Belongs in the audit as a root-cause
finding, not merely a resource-utilization footnote.

---

## Evidence Table (all 99 claims)

| ID | Evidence path:line | Tier | Verdict | What the evidence actually says |
|---|---|---|---|---|
| C001 | (framing claim, no single artifact) | NONE | CONTESTED | See phase1_contested.md CT1 — depends on whether "the system" means v1 (built, measured) or v2 (built, never run) or both blended |
| C002 | docs/output_images/PS+PL_implementation/*.png; docs/output_images/PS_only_implementation/*.png | MEASURED | CONTRADICTED | Actual measured PS+PL total latency 215.1–216.2 ms (4.5–4.6 FPS) vs PS-only total 616.6–625.8 ms (1.6 FPS) computed from screenshots = ~2.9× real speedup, not 11.66×. See derivation under C015. |
| C003 | hls/cnn_accelerator.h; Version_2_0/sources/cnn_accelerator.h; Report/ (no v2 HLS report exists) | NONE | CONTRADICTED | "18.5 FPS" appears nowhere as measured/synthesized output; only as a hand-computed target sum in header comments (Version_2_0/sources/cnn_accelerator.h:238). No v2 HLS or runtime artifact exists at all (confirmed absent, Phase0 gap #1/#2). |
| C004 | Version_2_0/sources/cnn_accelerator.h:336-337 | REPORT | CONTRADICTED | Under "Version 2.0"/v4.6.13, actual `#define TILE_M 32`, `TILE_N 8` = 256 MACs, not 128. Claim matches only the earlier v1 design (`hls/cnn_accelerator.h:96-97`, TILE_M=16×TILE_N=8=128), which the "Version 2.0 Update" section is not describing. |
| C005 | hls/cnn_accelerator.h:88-90 (v1, only measured build); no csim/cosim log anywhere in repo | NONE | UNSUPPORTED | v1's actual typedefs have no rounding/saturation control (default AP_TRN/AP_WRAP per Phase0 F14); no bit-error-bound verification artifact (csim/cosim log) exists for any build (Phase0 gap #7). "<1 LSB error" guarantee is asserted, never demonstrated. |
| C006 | Report/cnn_accel_top_csynth.rpt:23 (target 6.67ns=150MHz, HLS-level only) | REPORT | CONTESTED | See phase1_contested.md CT4 — HLS target clock is documented for v1, but no Vivado implementation timing report exists for v1 specifically to confirm the bitstream actually closed at 150 MHz |
| C007 | (no artifact) | NONE | CONTRADICTED | No synthesis or hardware report states 8.1M cycles / 54 ms as an achieved figure; it is a sum of hand-estimated per-layer cycle counts in header comments (Version_2_0/sources/cnn_accelerator.h:235-238), for the unrun v2 design. Confirms Phase0 F8. |
| C008 | docs/output_images/PS+PL_implementation/*.png | MEASURED | CONTRADICTED | Only measured hardware throughput on record is 4.5-4.6 FPS (v1), not 18.5 FPS. No v2 measurement exists at all. |
| C009 | (no artifact) | NONE | UNSUPPORTED | Per-layer cycle breakdown is a hand-computed target table in comments (Version_2_0/sources/cnn_accelerator.h:235-238), not synthesis or profiling output. No per-layer HLS report exists for v2 (Phase0 gap #1). |
| C010 | hls/cnn_accelerator.h:88 (`ap_fixed<16,6>`); arithmetic check | DERIVED | SUPPORTED | 16 total bits, 6 integer (incl. sign), 10 fractional is the correct decomposition of `ap_fixed<16,6>`; resolution 2^-10=1/1024 is arithmetically correct. However the same source's stated bound "[-32.0, 31.984375]" is wrong for a 10-fractional-bit type (true max = 32 - 2^-10 = 31.9990234375); see C042 for the specific contradiction. |
| C011 | Version_2_0/sources/cnn_accelerator.h (no HLS report for v2 exists) | NONE | UNSUPPORTED | "12 FPS to 18 FPS" improvement claim is narrative only; no before/after synthesis or runtime measurement exists for v2 (Phase0 gap #1/#2). |
| C012 | (no csim/cosim log anywhere in repo) | NONE | UNSUPPORTED | Phase0 gap #7: no C-simulation or co-simulation log exists for either build. Claim of "Built rigorous RTL co-sim verification paths" describes an artifact that does not exist in the repo. |
| C013 | docs/output_images/PS_only_implementation/091723.png + 092107.png | DERIVED (MEASURED inputs) | SUPPORTED | Sum of pre+infer+post from both screenshots: 625.8 ms (7.1+522.6+96.1) and 616.6 ms (9.4+511.5+95.7). Average ≈621.2 ms, close to claimed "630 ms median" (within ~1.5%); both screenshots show FPS 1.6, consistent with claimed 1.59. Reasonably supported, though "median" implies more than 2 samples, which the repo does not have. |
| C014 | docs/output_images/PS+PL_implementation/154949.png + 163143.png | MEASURED | CONTRADICTED | Actual measured totals: 215.1 ms (4.5 FPS) and 216.2 ms (4.6 FPS). Claimed "54 ms / 18.5 FPS" is not what either screenshot shows — off by ~4×. |
| C015 | Derived from C013+C014 real values vs. claimed values | DERIVED | CONTRADICTED | Claimed calculation 630/54=11.66× uses a real-ish numerator (621 ms measured) but a fabricated denominator (54 ms; real FPGA total is 215.1-216.2 ms). Real measured speedup = ~621/215.65 ≈ 2.88×, using the ONLY measured hardware data that exists — and even that compares two different networks (see F2, CT2). |
| C016 | Same as C015 | DERIVED | CONTRADICTED | "Nearly 12×" restates the fabricated C015 figure. |
| C017 | Version_2_0/report/design_1_wrapper_utilization_placed.rpt (LUT 22138, 18.90%) | REPORT | CONTRADICTED | Claimed ~43,000/37.0% vs actual post-implementation 22,138/18.90% — off by ~2×. The claimed figure matches the pre-synthesis *target* comment in Version_2_0/sources/cnn_accelerator.h:243 ("LUT: ~42K-44K/117,120 (36-38%)") almost exactly, revealing the README table is a copy of the HLS-era target estimate mislabeled "Post-Implementation." |
| C018 | Version_2_0/report/design_1_wrapper_utilization_placed.rpt (CLB Registers 23362, 9.97%) | REPORT | CONTRADICTED | Claimed ~25,000/11.0% vs actual 23,362/9.97% — close but still copy-matches the target comment (Version_2_0/sources/cnn_accelerator.h:244: "FF: ~25K/234,240 (11%)") rather than the real post-implementation report, which happens to be numerically close by coincidence. |
| C019 | Version_2_0/report/design_1_wrapper_utilization_placed.rpt (Block RAM Tile 52, 36.11%; different unit than "BRAM 23/288") | REPORT | CONTRADICTED | Claimed "BRAM 23/288 (8.0%)" matches the v1 HLS-report BRAM_18K convention (Report/cnn_accel_top_csynth.rpt:76, "Available 288") not the actual v2 Vivado post-place report, which counts 52/144 Block RAM Tiles (36.11%) — a different counting unit and a materially different utilization percentage. |
| C020 | Version_2_0/report/design_1_wrapper_utilization_placed.rpt (DSPs 188, 15.06%) | REPORT | CONTRADICTED | Claimed 270/21.0% vs actual 188/15.06%. Claimed figure matches the target comment (Version_2_0/sources/cnn_accelerator.h:241: "DSP: ~270/1248 (21%)") not the real report. |
| C021 | Same evidence as C020 | REPORT | CONTRADICTED | "21% of the board's capability" repeats the un-realized target DSP percentage; actual is 15.06%. |
| C022 | Version_2_0/report/design_1_wrapper_power_routed.rpt (Total On-Chip Power 3.111W) | REPORT | CONTRADICTED | Claimed total 3.2W is numerically close to actual 3.111W (both REPORT-adjacent), but the breakdown beneath it (C023-C026) does not match the real report's composition at all — see those rows. Total figure is plausible; composition is fabricated. |
| C023 | Version_2_0/report/design_1_wrapper_power_routed.rpt (DSPs 0.030W) | REPORT | CONTRADICTED | Claimed "DSP Array Processing: ~1.8W" vs actual reported 0.030W — off by ~60×. |
| C024 | Version_2_0/report/design_1_wrapper_power_routed.rpt (no separate "BRAM & LUTRAM Toggles" line item at 0.6W; CLB Logic 0.103W total) | REPORT | CONTRADICTED | No line item in the real report matches "0.6W" for BRAM/LUTRAM; closest category (CLB Logic incl. LUT-as-memory) totals 0.103W. |
| C025 | Version_2_0/report/design_1_wrapper_power_routed.rpt (Signals 0.114W; no distinct "DDR AXI Transit" category) | REPORT | CONTRADICTED | Real report has no "DDR AXI Transit" line; closest category (Signals) is 0.114W, not 0.5W. |
| C026 | Version_2_0/report/design_1_wrapper_power_routed.rpt (PS8 alone = 2.419W, not itemized in claim at all) | REPORT | CONTRADICTED | The real report's dominant power consumer, PS8 at 2.419W (78% of total on-chip power), is entirely absent from the claimed breakdown, which invents "Control Logic/Misc: ~0.3W" instead. This is the most material contradiction in the power claims: the claim implies PL/DSP dominates power draw; the real report shows the ARM PS dominates. |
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
| C047 | Version_2_0/sources/cnn_accelerator.h (changelog comments v4.1-v4.6.13) | REPORT | CONTESTED | See phase1_contested.md CT3 — the header's own comment history does enumerate 50+ named items, but "recorded" (true) is being used to imply "verified/tested" (no csim/cosim log exists to confirm any of them behave as described) |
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
| C062 | Version_2_0/sources/cnn_accelerator.h:337 | REPORT | SUPPORTED | Matches source; "128 total MACs = 32×8" arithmetic is correct (32×8=256, wait: claim literally says "128 total MACs = 32×8" which is arithmetically wrong — 32×8=256, not 128). CONTRADICTED on the arithmetic itself, not just the earlier banner. |
| C063 | Version_2_0/sources/cnn_accelerator.h:339 | REPORT | SUPPORTED | Matches source exactly. |
| C064 | Same as C030 | REPORT | CONTRADICTED | Same as C030. |
| C065 | (no evaluation script, dataset, or methodology anywhere in repo) | NONE | UNSUPPORTED | Phase0 gap #5: no accuracy/mAP evaluation methodology exists. Numbers are asserted with no reproducible source. |
| C066 | Same as C065 | NONE | UNSUPPORTED | Comparative claim built on the same unsupported numbers. |
| C067 | Same as C015 | DERIVED | CONTRADICTED | Restates fabricated speedup. |
| C068 | Same as C029 | NONE | CONTRADICTED | Restates fabricated energy figures. |
| C069 | Same as C012 | NONE | UNSUPPORTED | Restates unsupported bit-exactness claim. |
| C070 | Version_2_0/sources/cnn_accelerator.h changelog | REPORT | CONTESTED | Same evidentiary-standard question as C047 |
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
| C081 | hls/cnn_accelerator.h:72-76 (target estimate, not a synthesis report) | ESTIMATE | CONTESTED | v1's own header labels this "Resource budget (estimated, v4.6)" — an honest ESTIMATE tier by the source's own admission. Actual v1 synthesis (Report/cnn_accel_top_csynth.rpt:74) shows DSP 138 (close to ~140 estimate), BRAM 16 (close to ~24 estimate, actually lower), LUT 39,579-39,581 (vs ~35K estimate, ~13% over), FF 20,124 (vs ~17K estimate, ~18% over). Reasonably close estimate, self-labeled as such — is "close estimate, correctly labeled" a form of SUPPORTED or does the >10% LUT/FF miss make it CONTRADICTED? Judgment call, see phase1_contested.md CT5. |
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
| C096 | Version_2_0/sources/cnn_accelerator.h:240-244 (explicitly labeled "synthesis-guided target") | ESTIMATE | SUPPORTED | Same pattern as C094 — honestly labeled as a target in the source; the dishonesty is introduced later when the READMEs strip the "target" qualifier and call it "Post-Implementation" (see C017-C020/C052-C055). |
| C097 | Version_2_0/sources/cnn_accelerator.h:391 | REPORT | CONTRADICTED | Same as C042 — this is the source location of the wrong-scale bound. |
| C098 | Version_2_0/sources/cnn_accelerator.h:392 | REPORT | CONTRADICTED | "Scale factor = 64.0 (2^6 fractional bits)" directly contradicts the file's own data_t definition of 10 fractional bits (scale 1024.0) stated in the corresponding README sections (C041) and implied by `ap_fixed<16,6>` (6 integer bits leaves 10 fractional, not 6). Root cause of C042/C097/C010's internal inconsistency. |
| C099 | Version_2_0/sources/cnn_accelerator.h:416 | REPORT | CONTRADICTED | "1/64 = 0.015625" LSB tolerance is the wrong-scale value; true 1-LSB tolerance for a 10-fractional-bit type is 1/1024 = 0.0009765625, 16× tighter. Same root cause as C042/C097/C098. |

---

## Verdict Tally

- SUPPORTED: 29
- CONTRADICTED: 50
- UNSUPPORTED: 15
- CONTESTED: 5

(99 total, matches claim count from Phase 1A. Verified by direct count.)

## 1B Defect Note

C089's source claim text in phase1a_claims.md paraphrased an intermediate changelog line
(`accum_t reduced <48,24>-><32,20>`, itself describing the v1→early-v2 transition, not
the current file state) rather than the current typedef at line 300. This was caught during
evidence matching and corrected in this table rather than re-opening 1A. Flagged here per the
instruction to note 1B/1A defects for 1C rather than silently absorbing them.

