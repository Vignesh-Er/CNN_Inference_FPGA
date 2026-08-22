# Baseline Decision

Phase 3C. Rules on what `ref/fixed_v2.py` may be said to model, and adjudicates
whether this project may publish a speedup.

Read set: `logs/phase3_handoff.md`, `docs/QUANTIZATION_FORENSICS.md`,
`docs/CLAIMS_PROHIBITED.md`. The source tree was not re-opened.

---

## 1. What `ref/fixed_v2.py` models (3C.5)

### Ruling

> **`ref/fixed_v2.py` models build v2's fixed-point arithmetic as declared in
> source, driven with build v1's weights and v1's deployed layer schedule. It is
> faithful to v2's declared types by construction and unverified by execution.
> It models no system that has ever run.**

Chosen over "an unverified composite," which is the wrong label — see below.

### Justification

**The arithmetic is cleanly and wholly v2's.** `ref/fixed_v2.py` implements
`ap_fixed<16,6,AP_RND_CONV,AP_SAT>` for `data_t`/`weight_t`, `accum_t<36,22>`,
the explicit `prod_t<32,12>` intermediate, the relu-only pre-clamp gate, and
v2's `np.round` offline quantizer. Nothing in the numeric path is borrowed from
v1. There is no mixing of arithmetic.

**Driving it with v1's layer schedule is legitimate, not a frankenstein.** The
v2 IP is topology-agnostic: `img_height`, `img_width`, `in_channels`,
`out_channels`, `mode`, and `kernel_size` are runtime AXI-Lite parameters, not
compile-time constants. The layer sequence lives in the PS driver, not the RTL.
Running v1's `LAYERS` table through v2's arithmetic exercises the v2 IP exactly
as the IP is designed to be exercised.

**Accumulation order is preserved.** Order is governed by
`Acc_TileN → Conv_KY → Conv_KX → unrolled MAC_N`, which depends on `TILE_N`.
`TILE_N = 8` in both builds. `TILE_M` and `TILE_C` differ (16/8 in v1, 32/32 in
v2) but partition *independent* accumulators — separate output channels and
separate spatial columns — and cannot change any numeric result. So the model's
arithmetic is faithful to v2's RTL for the layers modelled.

**Why not "unverified composite."** "Composite" implies the numerics are mixed
or incoherent. They are not. The composite-ness lies entirely in the *workload*
— weights, layer schedule, and preprocessing are v1's — not in the arithmetic.
Using that label would simultaneously understate what the model validly shows
(v2's numerics are internally coherent and better-conditioned than v1's: mean
absolute error against the float64 reference 0.063 versus 0.369) and blur the
actual limitation, which is that the model says nothing about v2's *intended
task*.

### What it is not, and must never be called

- **Not a model of a deployed system.** v2 was never programmed onto hardware.
- **Not a prediction of v2's behaviour on v2's own detection head.** v2's driver
  targets 128→7 channels computed *in software* at 10×10 spatial. The committed
  `DetHead_w.npy` is (45,128,1,1) at 20×20. No 7-channel weight file exists
  anywhere in the repository (`docs/QUANTIZATION_FORENSICS.md`, provenance
  caveat; `docs/CLAIMS_PROHIBITED.md` PR11).
- **Not verified.** Fidelity to v2's RTL rests on source reading alone. No
  C-simulation, co-simulation, or hardware run exists for v2 against which the
  model could be checked. `vitis_hls` is absent from this environment.

New prohibition **PR23** enforces this. See §4.

### Phase 4 input — do not attempt here

**Which detection head build v2 was actually meant to have is unresolved and is
a Phase 4 question.** The evidence conflicts: v2's own driver implements 128→7
in software at 10×10; the only committed head weights are 128→45 at 20×20; v2's
header describes the 128→`det_ch` 1×1 accelerator path. Resolving this needs
file-level forensics — dates, provenance, which driver corresponds to which
bitstream — which is Phase 4's method, not Phase 3's. Recorded, not resolved.

---

## 2. Baseline adjudication (3C.2) — DOCUMENTED REFUSAL

### Ruling

> **No speedup may be published from this project's evidence. Not the fabricated
> one, not a corrected one, not a new one. There is no valid speedup available,
> and none can be produced from the artifacts that exist.**

### Why no corrected speedup can be salvaged

The fabricated 11.66× is already removed (PR1). The question 3C must answer is
whether a *valid* comparison can be reconstructed from the measured evidence.
It cannot, for a reason that is structural rather than procedural:

**The only CPU-side measurement in this repository is of a different network.**
Per PR1's substitute, the two CPU-only captures (616.6 ms, 625.8 ms total;
1.6 FPS) are **YOLOv3-Tiny at 416×416**. The FPGA captures (215.1 ms, 216.2 ms
total; 4.5/4.6 FPS) are **a custom 4-layer network at 160×160**. Different
architecture, different input resolution — 6.76× apart in input pixel count.
Their ratio is not an acceleration factor and never was.

**No CPU measurement of the deployed 160×160 network exists anywhere in this
repository.** That is the missing term, and it is not recoverable: the board is
damaged and unavailable (`docs/QUANTIZATION_FORENSICS.md` §2C.4), so no new
measurement can be taken.

A speedup requires two measurements of *the same workload* on two platforms.
This project has one workload measured on one platform, and a different workload
measured on the other. There is no arithmetic that repairs that.

### The symmetric trap, and why Phase 3's new artifacts do not spring it

Phase 3 created three software models. The most likely route by which a
fabricated speedup returns is someone timing `ref/float_model.py` and calling
it the CPU baseline. **That would be invalid, and it is now prohibited (PR24).**

`ref/float_model.py` is a bit-accuracy reference, not an implementation. It is
single-threaded Python/numpy; it uses an explicit tap-ordered accumulation loop
chosen to reproduce hardware accumulation order rather than to run fast; and it
executes on a development workstation, not the KV260's ARM PS. Its runtime
(≈2 s at seed42, against ≈26 s for the v1 fixed-point profile) measures the
harness. Dividing 211.1 ms by any of these numbers reconstructs precisely the
error PR1 removed, from a new and equally invalid denominator.

**A numpy reference is not a baseline.**

### And a weakened alternative is not a reason to revive a void comparison

Per the 3C.6 ordering constraint, both prior sub-decisions were made first, and
neither changes this ruling:

- `docs/FORMAT_DECISION.md` §1 ruled the v1 pre-clamp a **precision difference
  binding on zero elements**. So "v1 measured 211.1 / 211.3 ms" is **not**
  weakened — it stands as the project's strongest MEASURED claim, and Phase 3
  found no numerical defect in the build that produced it.
- §1 above ruled `fixed_v2` **not a model of any deployed system**. So the
  numerical-equivalence headline **is** correctly weakened.

One headline held, one weakened. Neither outcome licenses a speedup. The
strength of an alternative claim is not evidence about a different claim, and a
void comparison does not become less void because something else got weaker.

### What may be published instead

The absolutes, unchanged, per the existing substitutes in
`docs/CLAIMS_PROHIBITED.md` PR1, PR2, PR3, PR21 — each naming its build and
reporting both captures with their spread. Plus, newly available from Phase 3
and correctly scoped:

> "Build v1's fixed-point arithmetic was modelled in software against a float64
> reference on one synthetic input (seed 42). Mean absolute divergence: 0.369
> (v1) and 0.063 (v2 arithmetic on the same workload). The accumulator
> pre-clamp present in v1 and absent in v2 bound on zero elements at this
> vector. This is a numerical comparison on a single non-representative input,
> not an accuracy evaluation and not a performance comparison."

That statement is publishable at DERIVED tier with the synthetic-vector caveat
attached. It is not a headline and must not be dressed as one.

---

## 3. Summary of rulings

| # | Question | Ruling |
|---|---|---|
| 3C.4 | v1 pre-clamp: precision or correctness? | **Precision difference.** Binds on 0 elements at seed42. Narrowing wrap structurally precluded. `docs/FORMAT_DECISION.md` §1 |
| 3C.5 | What does `fixed_v2` model? | **v2's arithmetic on v1's workload.** Faithful by construction, unverified by execution, models no system that ran. §1 |
| 3C.1 | Format decision | **RESOLVED.** `weight_t`→`<16,2>`, `bias_t`→`<16,4>` adopted; `data_t` stays `<16,6>` and is now shown *necessary*, not spare. Future builds only. `docs/FORMAT_DECISION.md` §2 |
| 3C.2 | May a speedup be published? | **No. Documented refusal.** No CPU measurement of the deployed network exists and none can be produced. §2 |

---

## 4. New prohibitions

Added to `docs/CLAIMS_PROHIBITED.md` with substitutes and tiers, per the
standing rule that a prohibition without a substitute will be violated by
whoever next writes the README:

- **PR23** — describing `ref/fixed_v2.py` as modelling a real or deployed system
- **PR24** — timing any Phase 3 reference model and using it as a CPU baseline
  or speedup denominator
- **PR25** — presenting Phase 3 seed42 outputs as accuracy or validation
- **PR8 (amended)** — the claim that wrap-on-overflow "was active in the
  measured hardware" is overstated; corrected against the 3C.4 finding
