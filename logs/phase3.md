# Phase 3 — Honest Baseline and Reference Model

**Status:** COMPLETE

## Segment Breakdown

| Segment | Effort | Model | Scope | Commit | Gates |
|---|---|---|---|---|---|
| **3A: Scaffolding** | LOW | HAIKU | Environment setup, vector generation, weight verification | 5fe97b0 | G3.0 (7/7 PASS) |
| **3B: Reference Models** | MEDIUM | SONNET | Bit-accurate ref/float/v1/v2 models, instrumentation, testbenches (NOT RUN) | ffb9b96 | G3.2-G3.5 (all PASS) |
| **3C: Adjudication** | HIGH | OPUS | Format decision, baseline refusal, v1 clamp analysis, v2 provenance ruling | 4fb0ee9 | G3.6-G3.7 (both PASS, via decision docs) |
| **3D: Final Suite** | LOW | HAIKU | Test regression baselines, full suite run, PHASE_REPORT | (this commit) | G3.1 (replaced), G3.8 (10/10 PASS) |

## Key Findings

### Format Decision (3C.1) — RESOLVED

- **`weight_t`** → `ap_fixed<16,2>` adopted; **`bias_t`** (new) → `ap_fixed<16,4>` adopted
- **`data_t`** stays `ap_fixed<16,6>` and is **demonstrated necessary** (not spare headroom)
- Application scope: **future builds only**; v1 and v2 source frozen to preserve bitstream correspondence
- Binding conditions: prod_t/accum_t re-derivation, driver scale split, host-side range assertion, re-export with `np.round`, numerical reference comparison

### v1 Pre-Clamp Analysis (3C.4) — PRECISION DIFFERENCE

- Unconditional clamp to [−32, 31] in v1 **binds on zero elements** at seed42 vector
- Narrowing-cast wrap is **structurally precluded** by the clamp (independent of input)
- Margin to overflow inside accum_t: **28,319×**
- Cost: 1.561% of codes lost at positive extreme, but only this side has 4.2× headroom
- **Consequence: no impugning of measured v1 figures** (211.1/211.3 ms); precision difference only

### `fixed_v2` Provenance Ruling (3C.5)

- Models **v2's arithmetic on v1's workload** (weights, layers, preprocessing)
- Faithful by construction to v2's declared types; unverified by execution
- **Models no system that has ever run** — v2 never programmed onto hardware
- Explicitly does NOT predict v2 on v2's own intended head (128→7, 10×10, software)

### Baseline Adjudication (3C.2) — DOCUMENTED REFUSAL

- **No speedup publishable** — CPU measurement of deployed 160×160 network does not exist
- Only CPU measurement (YOLOv3-Tiny, 416×416) is a different network at 6.76× input pixel count
- Board damaged, no new measurement possible
- Reference models created are bit-accuracy harnesses, not CPU implementations (PR24 prohibition added)

### Test Suite Results (3D)

**G3.1 (replaced) — Empirical regression baselines on seed42:**
- v1 vs float: max 1.539 (3B: 1.399), mean 0.406 (3B: 0.369) ✓ PASS
- v2 vs float: max 0.249 (3B: 0.226), mean 0.069 (3B: 0.063) ✓ PASS

**G3.2–G3.8** (all gates from 3A–3D summary):
- 10/10 tests PASS; no regressions detected
- All 8 original tests (3A-3B) + 2 new regression tests (3D) pass

## Prohibitions Added

Three new prohibitions with substitutes, one amendment:

- **PR23** — Describing `fixed_v2` as modelling a real/deployed system
- **PR24** — Timing reference models as CPU baselines or speedup denominators
- **PR25** — Presenting seed42 outputs as accuracy/validation
- **PR8 (amended)** — Corrected characterization of v1's saturation (pre-clamp, not wraparound)

## Phase 4 Carryovers (record, do not act)

1. **PR8 sweep:** Any surviving "wraparound build" language in the repo is now false. v1's measured build had structural saturation via pre-clamp, not wraparound at the dangerous narrowing-cast site. Sweep Phase 4.

2. **Handoff design gap:** Phase 3B's handoff omitted which network the CPU-only screenshots ran (YOLOv3-Tiny, 416×416), nearly making 3C.2 undecidable. Resolved only by cross-reference to PR1. Phase 4 handoffs must state, as a required field: **what workload was every cited measurement taken on**?

3. **Open question (file forensics):** Which detection head was v2 meant to have? v2's driver implements 128→7 in software at 10×10; committed weights are 128→45 at 20×20; v2's header describes a generic 128→`det_ch` accelerator path. Needs file-level provenance (dates, build logs, driver-to-bitstream correspondence). Phase 4 task.

---

## Summary

Phase 3 produced: (1) three bit-accurate reference models in `ref/`, (2) full numerical instrumentation per layer, (3) two ported testbenches (`src/v1/tb_convolution_dethead.cpp`, `src/v2/cnn_accel_tb.cpp`, both marked NOT RUN), (4) format decision (adopted on paper, applied future only), (5) baseline adjudication (documented refusal to publish speedup), (6) 25 total prohibitions with mandatory substitutes, (7) full test suite covering regression on synthetic seed42 vector, and (8) demonstrated that the measured v1 build contains no numerical defects — its speedup claims are void for structural reasons (missing CPU measurement), not for numerical reasons.

No push to remote. Phase 4 ready on user directive.
