# CNN Inference on Xilinx Kria KV260 — Forensic Audit & Reference Model

A CNN object-detection accelerator implemented in Vitis HLS for the Xilinx Kria KV260
(Zynq UltraScale+ ZU5EV), carried through a complete four-phase audit: claim verification
against primary evidence, defect repair, bit-accurate software reference modeling, and a
final adjudicated decision on what performance claims this project can honestly publish.

This repository is not a demo dressed up with a benchmark slide. It is the full audit trail —
every number is tagged with the tier of evidence that supports it, every fabricated claim that
existed in earlier drafts is documented and struck, and the one number this project was tempted
to publish (an FPGA speedup) is formally **refused**, in writing, with the reasoning kept in
the repo rather than quietly dropped.

---

## What's actually in here

| Build | Bitstream | Status | MACs | Numerics |
|---|---|---|---|---|
| **v1** | 2026-02-17 | HLS-synthesized, **measured on real hardware** | 128 (TILE_M=16×TILE_N=8) | `ap_fixed<16,6>`, truncate + wrap |
| **v2** | 2026-03-14 | Vivado-implemented, timing-closed, **never programmed onto the board** | 256 (TILE_M=32×TILE_N=8) | `ap_fixed<16,6>`, round-to-even + saturate |

Two distinct HLS builds exist in this project's history. v1 is the one that ran — four
timestamped screenshots capture its measured latency (211.1 ms / 211.3 ms inference,
4.5 / 4.6 FPS) directly from the board. v2 is architecturally different (double the MACs,
different rounding/saturation semantics) and was fully implemented and timing-closed in
Vivado, but was never deployed. This repo keeps the two builds — and every claim made about
each of them — cleanly separated at all times.

---

## Why an audit, not just a build

An earlier draft of this project's documentation claimed an **11.66× speedup** and a
**54 ms** inference latency. Neither number survives contact with the evidence:

- The 54 ms figure appears nowhere in any synthesis report, log, or measurement — it is a
  hand-computed estimate left in a source comment, never verified against real hardware.
- The board's actual measured inference latency is **211.1–211.3 ms**, roughly 4× slower
  than the claimed figure.
- The comparison itself was structurally invalid regardless: the CPU baseline it was divided
  against ran a *different network* (YOLOv3-Tiny at 416×416) than the FPGA build (a custom
  4-layer network at 160×160) — a 6.76× difference in input pixel count. Dividing one by the
  other was never a speedup calculation.

Rather than quietly correcting the number, this project ran a full forensic pass: every
claim in every document was traced back to a primary artifact (a synthesis report, a
screenshot, a source `#define`, a bitstream header) or marked as unsupported. The result is
**25 documented prohibited claims**, each with the reasoning for why it's false and a
substitute statement that *is* supportable — so the mistake can't silently reappear in a
future README.

---

## Repository layout

```
docs/
  EVIDENCE_MANIFEST.md         SHA-256-verified inventory of all 46 imported evidence files
  ARCHITECTURE_VERSIONS.md     v1 vs v2 reconciliation: source defines, synthesis status,
                                measurement status, root-cause latency analysis
  QUANTIZATION_FORENSICS.md    Forensic resolution of the ap_fixed<16,6> scale defect
                                (documentation said scale=64; the deployed runtime used the
                                correct scale=1024 — the docs were wrong, not the hardware)
  CLAIMS_AUDIT.md              Full claim-by-claim evidence adjudication
  CLAIMS_PROHIBITED.md         25 prohibited claims, each with reason + substitute + tier
  FORMAT_DECISION.md           Resolved fixed-point format decision (weight_t / bias_t split)
  BASELINE_DECISION.md         The formal refusal to publish any FPGA-vs-CPU speedup, and why

evidence/
  v1/, v2/                     Bitstreams, .hwh files, HLS/Vivado reports, PS drivers — as-found
  measured/                    4 timestamped hardware screenshots (the only MEASURED tier data)
  orphan/                      Shared training weights, unassigned files

src/
  v1/, v2/                     HLS accelerator source (cnn_accelerator.cpp/.h) for each build,
                                with documented defects repaired and provenance preserved
  v1/tb_convolution_dethead.cpp, v2/cnn_accel_tb.cpp
                                Ported/authored C-simulation testbenches (NOT RUN — vitis_hls
                                unavailable in this environment; marked honestly, not silently)

ref/
  float_model.py               Golden float64 reference (no quantization)
  fixed_v1.py / fixed_v2.py    Bit-accurate ap_fixed emulation of each build's actual numerics
                                (rounding mode, saturation/wrap behavior, accumulator width)
  apfixed.py                   Reusable ap_fixed<W,I,Q,O> quantization engine
  network.py                   Shared 8-layer network definition + instrumented compute engine

tests/
  test_reference_models.py     10/10 passing — shape, divergence, accumulator wrap/saturation,
                                ReLU invariants, regression baselines against the float reference

tools/
  verify_weights.py            Re-verifies all 10 weight tensors against the evidence manifest
  gen_vectors.py                Deterministic synthetic test vector generator (seed=42)
  quant_forensics.py           Reproducible quantization-error analysis script
  run_tests.sh                 One-command environment setup + full test run

logs/
  phase0.md … phase3.md        Full audit trail: every phase's scope, gates, and findings
```

---

## The reference models — what they prove

`ref/` contains three independent software implementations of the deployed 8-layer network
(Conv1→Pool→Conv2→Pool→Conv3→Conv4→Pool→DetHead, 128→45-channel detection head at 20×20):

1. **`float_model.py`** — a float64 golden path, the numerical target both hardware builds
   approximate.
2. **`fixed_v1.py`** — v1's *exact* declared arithmetic: `ap_fixed<16,6>` with default
   truncate-toward-negative-infinity rounding and wrap-on-overflow, `accum_t<32,20>`, and the
   unconditional accumulator pre-clamp found in the source (`[-32, 31]`, applied even to the
   detection head's linear output).
3. **`fixed_v2.py`** — v2's *exact* declared arithmetic: `ap_fixed<16,6>` with round-half-to-even
   and saturate-on-overflow, `accum_t<36,22>`, an explicit `prod_t<32,12>` intermediate, and a
   relu-gated pre-clamp that exempts the linear path.

These aren't approximations — every rounding mode, saturation policy, and accumulator width
was read directly from `src/v1/cnn_accelerator.h` and `src/v2/cnn_accelerator.h` and reproduced
bit-for-bit in the Python model, including the exact hardware accumulation *order* (tile-then-
kernel-then-channel, matching the HLS loop nest). The full instrumentation — per-layer
accumulator range, wrap-event count, saturation-event count, and activation statistics — is
logged to JSON for every run.

**Key finding:** on a deterministic synthetic test vector, v2's numerics track the float64
golden model roughly **5.8× more closely** (mean absolute error 0.063 vs. 0.369) than v1's do —
driven by two independently confirmed causes: v1's truncating rounding mode, and v1's
accumulator pre-clamp discarding the top 1.56% of the activation type's representable range.
Neither of these findings changes what the measured 211 ms result *means* — the clamp was shown
to bind on zero elements at the tested vector, so v1's hardware measurement stands undiminished.

```bash
pip install -r requirements.txt
python -m ref.float_model      # golden reference
python -m ref.fixed_v1         # v1 bit-accurate model
python -m ref.fixed_v2         # v2 bit-accurate model
pytest tests/ -v                # full verification suite (10/10)
```

---

## The baseline decision

Phase 3 explicitly adjudicated whether this project could publish *any* FPGA-vs-CPU speedup
number, corrected or otherwise. The answer, documented in full in
[`docs/BASELINE_DECISION.md`](docs/BASELINE_DECISION.md), is **no** — and the reason is
structural, not cosmetic: the only CPU-side latency measurement in this repository was taken
on a different network (YOLOv3-Tiny, 416×416) than the one that ran on the FPGA (the custom
160×160 model). No CPU measurement of the deployed network exists anywhere in the evidence,
the board that could produce one is no longer available, and no software reference model can
stand in for that missing measurement — timing a Python numerics harness and calling it a CPU
baseline was explicitly identified and prohibited (`docs/CLAIMS_PROHIBITED.md`, PR24).

Rather than publish a number built on a mismatched comparison, this project publishes the
refusal itself, with the full reasoning kept alongside every other claim in the repo.

---

## What's MEASURED vs. everything else

Every quantitative claim in this project's documentation carries one of five explicit tiers:

| Tier | Meaning |
|---|---|
| **MEASURED** | Read directly off a timestamped hardware screenshot |
| **REPORT** | Output of a synthesis/implementation tool, or a value read from source |
| **DERIVED** | Arithmetic performed on MEASURED or REPORT values, shown in the open |
| **ESTIMATE** | A target or design intent — explicitly *not* a result |
| **NONE** | No supporting artifact exists — the claim is deleted, not restated |

The only MEASURED latency and throughput figures in this entire project are the four
hardware screenshots in `evidence/measured/`: **211.1 ms / 211.3 ms** inference,
**215.1 ms / 216.2 ms** end-to-end, **4.5 / 4.6 FPS** — both captures reported as a pair,
never collapsed to a single "the" number.

---

## Quick start

```bash
git clone https://github.com/Vignesh-Er/CNN_Inference_FPGA.git
cd CNN_Inference_FPGA
pip install -r requirements.txt

# Verify the 10 committed weight tensors against their recorded SHA-256 hashes
python tools/verify_weights.py

# Run the full reference-model test suite
bash tools/run_tests.sh
```

To read the audit itself, start with [`docs/CLAIMS_PROHIBITED.md`](docs/CLAIMS_PROHIBITED.md)
(what was wrong and why) and [`docs/BASELINE_DECISION.md`](docs/BASELINE_DECISION.md)
(what this project will and won't claim as a result).

---

## License

MIT — see [`LICENSE`](LICENSE).
