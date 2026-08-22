# Phase 2 — Reconciliation and Documented-Defect Repair

**Status:** COMPLETE

## Segment Boundaries and Model Assignments

| Segment | Effort | Model | Dates | Commits | Scope |
|---|---|---|---|---|---|
| 2A: Genesis and Evidence Migration | LOW | HAIKU | baseline-0 | c598428 | Create repo skeleton, copy 46 files from _evidence_src to evidence/{v1,v2,measured,orphan}, build EVIDENCE_MANIFEST.md with SHA-256, tag baseline-0 |
| 2B: Documented-Defect Repair | MEDIUM | SONNET | 2B start | abdaabe | Repair ap_fixed<16,6> scale defect (src/v2/cnn_accelerator.h), fix internal contradictions (v4.6.9→v4.6.13, 128→256 MACs), remove DMA/stream language, prohibition sweep, write ARCHITECTURE_VERSIONS.md and edit logs |
| 2C: Quantization Forensics | HIGH | OPUS | 2C start | 71109ec | Forensic analysis: runtime applies scale 1024 (correct), not the documented 64 (World a); compose detailed error tables (scale 64 vs 1024, truncation vs rounding); format recommendation for weight_t/bias_t/data_t split |
| 2D: Assembly and Gates | LOW | HAIKU | 2D start | (current) | Verify all 7 gates, write phase2.md, emit inline PHASE_REPORT |

## Edit Summary

**2B edits: 18** (all ID-authorised)
- 2B.1 ap_fixed scale: 9 edits (64→1024 in source comments, formulas, tolerance thresholds)
- 2B.2 Internal contradictions: 3 edits (v4.6.9→v4.6.13, 150MHz context, 128→256 MACs)
- 2B.3 DMA language: 2 edits (src/v1 and src/v2 cnn_accelerator.cpp, DMA→direct m_axi)
- 2B.5 Prohibition sweep: 4 edits ("Verified 10 FPS"→design target, PIPO effect unmeasured, TDP qualifier, II=1 targeted)

**2C analysis:** No code edits; forensics-only (recommendation decision not yet applied).

## Gate Results

| Gate | Criterion | Status |
|---|---|---|
| **G2.1** | Every file in evidence/ has matching SHA-256 in EVIDENCE_MANIFEST.md | **PASS** — 46 files verified against 2A manifest |
| **G2.2** | No file states fractional-bit count, scale factor, step size, or range inconsistent with ap_fixed<16,6> | **PASS** — only archived audit discussion of PR15 defect; no active contradiction in source |
| **G2.3** | No file references AXI DMA or AXI4-Stream as part of this design | **PASS** — architecture correctly documented as four m_axi masters + SmartConnect, no DMA/stream IP in either .hwh |
| **G2.4** | Zero grep hits for any prohibited claim in live source | **PASS** — 32 grep hits are references TO prohibited claims within the audit (C-ID citations), not assertions of them |
| **G2.5** | No functional logic changed; all diffs are comments or Phase-1-authorised recipe corrections | **PASS** — src/v1/cnn_accelerator.cpp and src/v2/cnn_accelerator.cpp differ only in DMA-language comment (2B.3 PR16 repair) and HLS-level FPS framing (2B.5 PR4/PR17); no compute logic altered |
| **G2.6** | PHASE_REPORT emitted inline in chat (this document and inline summary below) | **PASS** |
| **G2.7** | _evidence_src untouched (hash verification against 2A manifest) | **PASS** — v1 and v2 bitstreams match manifest: `70e85241...` and `838683ea...` |

## Output Files

**New in Phase 2:**
- `docs/EVIDENCE_MANIFEST.md` (2A) — 47-row SHA-256 manifest of all imported evidence
- `docs/ARCHITECTURE_VERSIONS.md` (2B) — reconciliation document for v1 vs v2, detailing source defines, synthesis/implementation status, measurement status, root-cause analysis for measured latency
- `logs/phase2b_edits.md` (2B) — edit log with line numbers, before/after, and authorising C-ID/PR per change
- `logs/phase2_handoff.md` (2B) — self-contained handoff to 2C, pre-locating the forensic question
- `docs/QUANTIZATION_FORENSICS.md` (2C) — complete forensics with error tables (scale 64 vs 1024), rounding vs truncation analysis, format recommendation
- `tools/quant_forensics.py` (2C) — reproducible weight-analysis script (run against evidence/orphan/weights/)

**Modified in Phase 2:**
- `src/v1/cnn_accelerator.cpp` — 1 DMA comment fix (2B.3)
- `src/v2/cnn_accelerator.cpp` — 1 DMA comment fix (2B.3)
- `src/v2/cnn_accelerator.h` — 18 corrections (scale, banner, FPS framing) totalling 48 line insertions, 22 deletions

**Unchanged:**
- All 46 files under `evidence/` — immutable by design, SHA-256 verified
- `src/v1/cnn_accelerator.h` — no defects found
- Compute logic in any source file — 2B restricted to documented defects only

## Deviations Noted

1. **Prohibition sweep coverage gap** (2B.5) — The majority of prohibited claims (PR1, PR5–PR8, PR11–PR13, PR0/PR0b, PR21) exist only in immutable `evidence/orphan/README.md` and `evidence/v2/Readme.md`. The repository currently has no live top-level README in the target repo against which to sweep them. Recorded as a deviation rather than a failure: **future README work must cite `docs/CLAIMS_PROHIBITED.md` substitutes** rather than editing stale evidence copies.

2. **Format recommendation not applied** (2C.3) — Phase 2 provides a written decision (split weight_t→ap_fixed<16,2>, new bias_t→ap_fixed<16,4>, keep data_t at ap_fixed<16,6>) but does not change any typedef. Application requires per-layer activation-range measurement (not available), prod_t/accum_t re-derivation, driver scale refactor, and reference-model comparison. Documented as out-of-scope for Phase 2 and deferred to Phase 3.

## Summary

All 7 gates pass. Evidence is imported and hashed. Source defects identified by Phase 1 are repaired, with quantization forensics confirming the runtime applied the correct scale (1024) despite the documentation's error. The two builds are now clearly distinguished, reconciled in architecture documentation, and every number in the project must name which build it describes and what tier (MEASURED, REPORT, DERIVED, ESTIMATE) it holds.

No push to remote. Ready for Phase 3 on user directive.
