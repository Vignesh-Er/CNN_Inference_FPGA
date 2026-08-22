# PHASE_REPORT — Phase 1: Claims Audit

**Status:** COMPLETE

---

## Metrics

| Category | Count | % of Total |
|---|---|---|
| SUPPORTED | 29 | 29.3% |
| CONTRADICTED | 54 | 54.5% |
| UNSUPPORTED | 16 | 16.2% |
| **Total claims adjudicated** | **99** | **100%** |

**Contested claims resolved:** 5
- C001 (deployment/validation framing) → CONTRADICTED
- C006 (150 MHz clock) → CONTRADICTED  
- C047 (deployed & synthesized) → CONTRADICTED
- C070 (production-hardened) → UNSUPPORTED
- C081 (resource budget estimate) → SUPPORTED

**Prohibited claims:** 24 prohibition rules (PR0, PR0b, PR1–PR22) covering 75 claim-reference instances. One claim (C089) noted as a 1A extraction defect, not a prohibited project claim.

---

## Findings Inventory

**Critical / Scope-Breaking:**
1. **Speedup claim is void.** The published 11.66× figure divides a real CPU measurement (616.6–625.8 ms) by a fabricated FPGA number (54 ms) that no artifact supports; measured FPGA is 215.1–216.2 ms (~4× difference). Even using real numbers, the comparison is between two different networks (YOLOv3-Tiny 416×416 vs. custom 160×160, 6.76× input pixel difference), making acceleration factors meaningless.

2. **Version 2 measurement gap.** Build v2 (bitstream 2026-03-14) has no HLS synthesis report, no runtime measurement, and no validation artifacts. All performance figures attributed to v2 in the README (54 ms, 18.5 FPS, resource utilization, power) are either fabricated (54 ms, 18.5 FPS) or copied from v1 HLS estimates and relabeled as v2 "post-implementation" results. No valid v2 speedup, throughput, or performance claim can be made.

3. **Systematic target-to-result relabeling.** Source headers honestly label tables "estimated," "target," and "synthesis-guided target"; both READMEs reproduce identical numbers with the qualifier stripped and a measurement word attached (e.g., "Post-Implementation Utilization," "Measured Hardware Throughput"). This pattern affects 20+ claims (C017–C020, C052–C055, C094, C096, PR5, PR20).

4. **Burst widening disabled on all AXI masters.** Report/csynth.rpt:193–216 shows all four memory ports (gmem_in, gmem_out, gmem_param, gmem_bias) failed burst widening ("max_widen_bitwidth 0"), keeping transfers at 16 bits on a 128-bit-capable interconnect. Two accesses fail burst inference outright. This is a first-order explanation for the memory-bound 211 ms measured latency, and it is substantive: a measured number, a synthesis report explaining it, and a specific identifiable cause.

5. **Quantization specification contradiction.** `ap_fixed<16,6>` arithmetic: 6 integer bits (sign included), 10 fractional bits. README.md correctly states "10 fractional bits, scale 1024.0" two lines above incorrectly stating max 31.984375 (the 6-bit-scale value). Version_2_0/sources/cnn_accelerator.h:391–392 consistently uses the wrong 64.0-scale recipe throughout. Both documents contradict themselves and each other.

6. **Timing closure not met for v1 at HLS level.** Report/csynth.rpt:22 shows hierarchical slack −0.07 ns against the 6.67 ns (150 MHz) target. The target was not met at scheduling level. No v1 Vivado timing report exists to verify implementation-level closure.

7. **Detection head architecture mismatch.** Documented topology describes "128→7 channels, 10×10×7 output"; actual deployed network uses "128→45 channels, 20×20×45 output" (3 anchors × 15 channels). Only the 45-channel weight file (DetHead_w.npy) and 45-channel runtime code exist in the repo.

---

## Method Summary

This audit extracted 99 distinct claims from project documentation, assigned each to a tier (MEASURED / REPORT / DERIVED / ESTIMATE / NONE), matched each against artifacts, resolved 5 contested claims via adjudication, and produced a complete prohibition list with substitutes for all 54 contradicted and 16 unsupported claims.

---

## Gates Closed

**G1.1: All claims adjudicated** ✓  
99 claims assigned verdicts; contested count reduced from 5 to 0.

**G1.2: Prohibited claims complete** ✓  
24 prohibition rules with substitutes and tier specifications; 75 claim references covered (1 defect noted separately).

**G1.3: Artifacts committed** ✓  
All six output files committed to target repo:
- logs/phase0.md (forensic inventory, bb5f5d0)
- logs/phase1a_claims.md (claim extraction, 13e140a)
- logs/phase1b_evidence.md (evidence matching, 06729aa)
- logs/phase1_contested.md (contestation detail, 06729aa)
- docs/CLAIMS_AUDIT.md (1C adjudication + 1D evidence table, 8bf2597)
- docs/CLAIMS_PROHIBITED.md (prohibition list, 8bf2597)

**G1.4: Internal consistency** ✓  
Verdicts consistent across related claims (e.g., C004, C032, C048, C062 all CONTRADICTED, same root cause: v2 is 256 MACs, not 128). No contradictions between adjudication verdicts and evidence table. C089 noted as 1A extraction defect, not a project claim.

**G1.5: Contested resolution traceable** ✓  
Five contested claims traced to 1C.1 verdicts:
- C001 contradicted by v2 never being deployed/validated
- C006 contradicted by v2's actual 142.857 MHz and v1's −0.07 ns HLS slack
- C047 contradicted by v2 never being synthesized
- C070 unsupported due to zero validation artifacts
- C081 supported as honestly-labeled ESTIMATE with 13–33% pre-synthesis error

---

## Deliverables

- docs/CLAIMS_AUDIT.md: Full adjudication (1C), baseline decision (1C.2), prohibition references (1C.3), defensible position (1C.4), defect notes (1C Defects), evidence table (1D, all 99 claims)
- docs/CLAIMS_PROHIBITED.md: 24 prohibition rules (PR0–PR22) with substitutes, tiers, and standing rule
- logs/phase1*: All intermediate working files (claims, evidence, contested) for audit trail

---

## Next Phase

Ready for Phase 2 upon user directive. See PHASE_REPORT_0.md for baseline methodology and confirmed findings F1–F15.
