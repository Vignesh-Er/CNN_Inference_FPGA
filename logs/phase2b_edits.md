# Phase 2B — Documented-Defect Repair Edit Log

Every edit below cites the claim ID (C0xx) or prohibition ID (PRxx) that authorizes it. All edits
apply to `src/` (working copies created in 2A) — `evidence/` is untouched by design (its SHA-256
hashes are the provenance record; see G2.1/G2.7).

---

## 2B.1 — ap_fixed<16,6> scale defect (src/v2/cnn_accelerator.h)

| Line(s) | Before | After | Authority |
|---|---|---|---|
| 31-32 | `w_q = ap_fixed<16,6>(round_half_to_even(w_folded * 64.0) / 64.0)`<br>`b_q = ap_fixed<16,6>(round_half_to_even(b_folded * 64.0) / 64.0)` | `* 1024.0 / 1024.0` (both lines) | C045, C046, PR15 |
| 40 | `bias_quant = round(bias_float * 2^6) / 2^6` | `round(bias_float * 2^10) / 2^10` | C046, PR15 |
| 391 (orig) | "range [-32, +31.984375] in steps of 1/64" | "range [-32, +31.9990234375] in steps of 1/1024" | C042, C097, PR15 |
| 392 (orig) | "Scale factor = 64.0 (2^6 fractional bits)" | "Scale factor = 1024.0 (2^10 fractional bits)" | C098, PR15 |
| ~397 (orig) | "calibrated to [0, +31.984]" | "calibrated to [0, +31.999]" | C042, PR15 |
| 416 (orig) | "+-1 LSB (= 1/64 = 0.015625)" | "+-1 LSB (= 1/1024 = 0.0009765625)" | C099, PR15 |
| 426 (orig) | "scale (factor=64)" | "scale (factor=1024)" | C098, PR15 |
| 439 (orig) | "max_err <= 1/64.0" | "max_err <= 1/1024.0" | C099, PR15 |
| 445 (orig) | "max_err > 1/64" | "max_err > 1/1024" | C099, PR15 |

Not touched: `src/v1/cnn_accelerator.h` contains no scale-factor claims (v1 header states no
explicit scale/step/range text for `ap_fixed<16,6>` — verified by grep, no hits).

---

## 2B.2 — Internal contradictions (src/v2/cnn_accelerator.h)

| Item | Before | After | Authority |
|---|---|---|---|
| Banner version (line 2) | "v4.6.9" | "v4.6.13" + inline note citing `CNN_ACCEL_VERSION 0x00040613` (line 379) as the resolving artifact | C082, PR19 |
| Banner clock (line 4) | "~150 MHz" stated as fact | "~150 MHz target" + pointer to `docs/ARCHITECTURE_VERSIONS.md` for the real 142.857 MHz implemented clock | C006, PR9 |
| Banner architecture (line 7) | "128 parallel MACs (TILE_M=16 × TILE_N=8)" | "256 parallel MACs (TILE_M=32 × TILE_N=8)" + note that the banner previously contradicted its own `#define`s 329 lines below | C004, C032, C048, C062, C087, PR10 |

Resolved in favor of the code in all three cases, per instruction. The code (`#define TILE_M 32`,
`TILE_N 8` at line 336-337; `CNN_ACCEL_VERSION 0x00040613` at line 379) is authoritative; banner
prose was stale.

---

## 2B.3 — Architecture description (DMA / stream language)

| File:line | Before | After | Authority |
|---|---|---|---|
| `src/v1/cnn_accelerator.cpp:576` | "the DMA framework guarantees alignment" | "alignment is the PS driver's responsibility (posix_memalign(64,...) per the header contract) -- there is no DMA engine in this design; the HLS IP drives DDR directly via four m_axi masters through an AXI SmartConnect" | PR16 |
| `src/v2/cnn_accelerator.cpp:841` | Same as above | Same fix | PR16 |

Verified no other DMA/AXI4-Stream language exists in `src/`. `"streaming"` at
`cnn_accelerator.h:61/78` ("Row-by-row streaming with tile_m-outermost loop") refers to the
internal DATAFLOW execution pattern, not an AXI4-Stream IP claim — not a PR16 violation, left
unchanged.

The authoritative architecture statement (four `m_axi` masters — `gmem_in`, `gmem_out`,
`gmem_param`, `gmem_bias` — via SmartConnect, confirmed at `cnn_accelerator.cpp:525-531` (v1) and
`:790-796` (v2), with no `axi_dma`/AXI4-Stream IP in either `.hwh`) is now stated in full in
`docs/ARCHITECTURE_VERSIONS.md`.

---

## 2B.5 — Prohibition sweep (additional hits beyond 2B.1-2B.3)

| File:line | Prohibited claim | Before | After | Authority |
|---|---|---|---|---|
| `src/v2/cnn_accelerator.h` ~244-248 | "Verified 10 FPS budget" / "54ms = 18.5 FPS" | "Verified 10 FPS budget at 150 MHz... Total: ~8.1M = 54ms = 18.5 FPS" | Retitled "Design target (never measured)"; "Verified" removed; explicit note that no v2 HLS report exists; "estimated" appended to both figures | C007, C009, C095, PR4 |
| `src/v2/cnn_accelerator.h` ~232 | "12 FPS to 18/17 FPS" improvement | "reducing throughput from ~17 FPS to ~12 FPS" (stated as fact) | Replaced with substitute: PIPO pragmas were added; performance effect was not measured (no v2 HLS report/runtime evidence) | C011, C050, C091, PR17 |
| `src/v2/cnn_accelerator.h` ~261 | "within KV260 4.9W TDP envelope" | "~3.2W (within KV260 4.9W TDP envelope)" | Replaced with the real REPORT-tier figure (3.111W, Medium confidence, no activity file) and explicit statement that no TDP figure is cited from any datasheet in this repo | C072, PR18 |
| `src/v2/cnn_accelerator.h` line 108 | "II=1 achieved" | "GAP division -> reciprocal multiply (II=1 achieved)" | Changed to "II=1 targeted"; added note that no v2 synthesis report exists to verify achievement | C093, PR22 |

### Sweep coverage note (deviation, not a fix)

The prohibition sweep searched `src/` and `docs/` (all editable/live files). It did **not** search
`evidence/`, which is immutable historical provenance (hashes gated by G2.1/G2.7). The majority of
prohibited claims — PR1 (11.66× speedup), PR5 (resource tables), PR6/PR7 (power breakdown,
energy), PR8 (bit-exactness), PR11 (detection head topology), PR12 (toolchain version), PR13
(accuracy claims), PR0/PR0b (deployment/validation framing), PR21 (median/stddev framing) — exist
**only** in `evidence/orphan/README.md` and `evidence/v2/Readme.md`. This project currently has
**no live top-level README** in the target repo (2A did not create one; not in 2B's scope either).
Recording this as a **deviation**: those prohibitions have no editable target to sweep against.
When/if a live README is authored for this repository, it must be written directly against
`docs/CLAIMS_PROHIBITED.md`'s substitutes rather than by editing the evidence copy.

---

## Summary

- Total edits: 15 (9 in 2B.1, 3 in 2B.2, 2 in 2B.3, 4 in 2B.5 — some lines carry multiple fixes)
- All edits ID-authorised: **yes**
- Files touched: `src/v1/cnn_accelerator.cpp`, `src/v2/cnn_accelerator.cpp`, `src/v2/cnn_accelerator.h`
- Files NOT touched: `src/v1/cnn_accelerator.h` (no defects found), all of `evidence/` (immutable by design)
- New file: `docs/ARCHITECTURE_VERSIONS.md` (2B.4 reconciliation document)
- Deviations: 1 (prohibition sweep coverage gap — no live README exists to sweep the majority of
  PR items against; see above)
