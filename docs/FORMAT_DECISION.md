# Format Decision

Phase 3C. Resolves the fixed-point format question left on paper by
`docs/QUANTIZATION_FORENSICS.md` §2C.3, and rules on the v1 accumulator
pre-clamp discovered by Phase 3B.

Read set: `logs/phase3_handoff.md`, `docs/QUANTIZATION_FORENSICS.md`,
`docs/CLAIMS_PROHIBITED.md`. The source tree was not re-opened. Facts needed
but not inlined by 3B are recorded as 3B defects in §4, not fetched.

---

## 1. The v1 accumulator pre-clamp (3C.4)

Build v1 applies `if (val > accum_t(31)) val = accum_t(31); if (val <
accum_t(-32)) val = accum_t(-32);` unconditionally — to every mode, including
`MODE_CONV_LINEAR`, which is the detection head. Build v2 gates the same clamp
behind `relu_mode`, exempting the detection head entirely.

### Did it bind at seed42?

**No. Zero elements, in either direction.**

| | v1 DetHead accumulator | clamp bound | binds? | headroom |
|---|---|---|---|---|
| minimum | −18.513428 | −32 | no | 1.728× |
| maximum | +7.377441 | +31 | no | 4.202× |

The instrumented `accum_min`/`accum_max` in `ref/log_fixed_v1_seed42.json` track
the running extremes across **every intermediate partial sum**, not only the
final post-bias value. So no partial sum at any of the 128 accumulation steps
came within 1.7× of either bound.

**v2's unclamped range on the same elements:** [−19.661, +7.872] — also entirely
inside [−32, +31]. The clamp v1 applies and v2 omits would have been inert on
v2's values too. The v1/v2 DetHead divergence reported in the handoff
(max 1.176, mean 0.306) is therefore attributable **entirely to rounding mode
and accumulator width**, with **zero contribution from the clamp gate** at this
vector. That is a sharper attribution than 3B was able to state.

### Could AP_WRAP ever have engaged in v1?

Two distinct wrap sites, with opposite answers:

1. **The `accum_t` → `data_t` narrowing cast: structurally precluded.** The
   clamp executes immediately before the cast. Any value in [−32, +31] is
   inside `data_t`'s representable range [−32, +31.9990234375]. Wrap at this
   cast is unreachable **by construction**, independent of input. This is the
   dangerous site — a wrap here is a full-scale sign flip, +31.99 → −32.
2. **Inside `accum_t` during accumulation: not precluded, but empirically
   remote.** `accum_t` is `ap_fixed<32,20>` with `AP_WRAP`, range ±524 288. The
   clamp runs after accumulation and cannot protect it. Observed worst-case
   partial sum: 18.513 — a **28 319× margin**.

### Ruling

**Precision difference, not a correctness defect. Binds on 0 elements at seed42.**

The clamp is a deliberate guard, not an oversight. Its only deviation from ideal
saturation is the upper bound at +31 instead of `data_t`'s true maximum
+31.9990234375, which forfeits **1 023 of 65 536 codes (1.561 %)** at the extreme
positive end. The lower bound, −32, is *exactly* `data_t`'s minimum, so the
negative half is not truncated at all — on that side the clamp is
indistinguishable from `AP_SAT`.

This matters for the risk profile: the side with the *least* headroom (negative,
1.728×) is the side where the clamp is **inert by construction**, and the side
where the clamp actually deviates (positive) had **4.202×** headroom. The
probability that this clamp changed any value v1 computed is lower than the raw
headroom figures suggest.

Against that 1.561 % top-end trim, the clamp buys structural immunity to a
sign-flipping narrowing wrap. That trade is correct. It is not a defect.

### What this means for statements about what v1 computed

**Nothing about the measured v1 result is impugned by the clamp.** The
211.1 ms / 211.3 ms figures and the 4.5 / 4.6 FPS figures stand at MEASURED tier,
undiminished. Phase 3 found no numerical defect in the build that produced them.

### The bound I can and cannot establish

**Can establish:** at `vectors/input_160x160x3_seed42.npy`, the clamp bound on
zero elements of zero layers, with ≥1.7× headroom on every intermediate partial
sum, and the narrowing-cast wrap was structurally unreachable regardless of input.

**Cannot establish:** that the clamp never bound on the camera frames that
produced the four measured screenshots. Seed42 is uniform random noise —
spatially uncorrelated, which is a *low-energy* input for a convolutional
feature extractor relative to natural images. Real camera input could drive
larger activations. No activation capture from the board exists, and per
`docs/QUANTIZATION_FORENSICS.md` §2C.4 the board is damaged and unavailable, so
no such capture can be produced now. **This is permanently unresolvable from the
available artifacts** and must not be presented as resolved.

The narrowing-wrap immunity in site (1) above is the one part that *is*
input-independent, and is therefore the only clamp-related property that may be
stated without a vector caveat.

---

## 2. Format decision (3C.1) — RESOLVED

`docs/QUANTIZATION_FORENSICS.md` §2C.3 left this as "a decision on paper" behind
five gates. It is resolved here. The reasoning that unlocks it:

**The weight and bias format decision depends only on weight and bias extrema,
which are exact, static, and SHA-256-verified** (`tools/verify_weights.py`, 10/10
PASS). It does not depend on activation calibration at all. Gate 1 — the missing
calibration set — blocks `data_t` and nothing else. That gate was applied too
broadly in Phase 2C.

### Adopted

| Type | From | To | Range | Frac bits | Status |
|---|---|---|---|---|---|
| `weight_t` | `ap_fixed<16,6>` | **`ap_fixed<16,2,AP_RND_CONV,AP_SAT>`** | [−2, +2) | 14 | **ADOPTED** |
| `bias_t` (new) | shared `weight_t` | **`ap_fixed<16,4,AP_RND_CONV,AP_SAT>`** | [−8, +8) | 12 | **ADOPTED** |
| `data_t` | `ap_fixed<16,6>` | **`ap_fixed<16,6>`** | [−32, +32) | 10 | **UNCHANGED — and now shown necessary** |

Binding constraints (from `docs/QUANTIZATION_FORENSICS.md` §2C.3 tensor table):
`DetHead_w` max 1.046102 → `I=2` required, 1.91× headroom. `DetHead_b` min
−3.976290 → `I=4` chosen over the arithmetically-sufficient `I=3` (1.006×
headroom is not headroom), 2.01× headroom.

### `data_t` is not "wasted headroom" — 3B settled this

§2C.3 called `data_t`'s five apparently-spare integer bits "unquantified
headroom." Phase 3B quantified them, and the answer is that `I=6` is **the
minimum that works**:

- `ap_fixed<16,5>` spans [−16, +15.9995]. The observed DetHead output reaches
  **−19.661** (v2) / **−18.514** (v1). It would bind.
- Therefore `data_t` cannot be narrowed by even one integer bit.

Observation, recorded but **not** adopted as a recommendation: the backbone
conv layers peak at 8.203 (v2 Conv4), which would fit `ap_fixed<16,5>`. A
per-role split of `data_t` — narrower for backbone activations, `I=6` for
detection logits — is arithmetically available for a 1-bit gain. **It is not
recommended**, because that gain depends on activation ranges measured from
a synthetic vector, and Gate 1 remains in force for every `data_t` change.
Seed42 is not a calibration set.

### Application scope — decided, not deferred

- **`src/v1/`: FROZEN. The adopted format is NOT applied.** v1's source must
  continue to correspond to the bitstream that produced the only measured
  evidence this project has. Editing its typedefs would sever that
  correspondence and destroy the provenance of the 211.1/211.3 ms and 4.5/4.6 FPS
  figures. This is not caution; it is the reason the measurement is citable.
- **`src/v2/`: NOT applied.** v2's bitstream is already Vivado-implemented and
  timing-closed (2026-03-14). Editing typedefs desynchronizes source from that
  artifact too, and the re-implementation could not be verified — no `vitis_hls`
  in the environment, board unavailable.
- **Any future build (v3+): the adopted format is BINDING**, conditional on the
  three engineering gates below being executed as part of that build.

What remains is implementation, not decision. The format is settled.

### Mandatory conditions on any future adoption

1. **`prod_t` / `accum_t` re-derivation.** `<16,6> × <16,2>` yields a natural
   product of `<32,8>` with 24 fractional bits, not the current `<32,12>`.
   `accum_t`'s split must be re-derived against it and against the 3×3×128
   accumulation depth. Changing `weight_t` alone is a silent precision
   regression, not an improvement.
2. **Per-tensor driver scale split.** Host side must apply 2¹⁴ to weights, 2¹²
   to biases, 2¹⁰ to activations — separately, per tensor. Both existing drivers
   apply one scalar scale to everything. A mismatch is a catastrophic scaling
   bug with no compile-time signal.
3. **Host-side range assertion, mandatory.** Abort before `.astype(np.int16)` if
   `max|w| ≥ 2.0` or `max|b| ≥ 8.0`. Headroom is 1.91× and 2.01× — real, but a
   retrain or BN re-fold could breach either silently.
4. **Re-export with `np.round`, not `.astype`**, closing v1's truncation defect
   (`docs/QUANTIZATION_FORENSICS.md` §2C.1 sub-finding) at the same time.
5. **Numerical comparison via the Phase 3 reference models.** This gate is now
   *instrumentable* — `ref/network.py` accepts a type profile — but has **not
   been discharged**: no `<16,2>`/`<16,4>` variant has been run. Adoption in a
   future build requires running it and showing the new formats track the float64
   reference at least as closely as the current ones.

---

## 3. Effect on the baseline question

Per the 3C.6 ordering constraint, this section feeds `docs/BASELINE_DECISION.md`:

- The pre-clamp ruled a **precision difference binding on zero elements** means
  **"v1 measured 211.1 / 211.3 ms" is not weakened.** It remains this project's
  strongest MEASURED claim. Phase 3 found no numerical defect in the measured
  build.
- No format change was applied to any existing build, so no measured figure is
  invalidated by §2.

Neither result licenses a speedup claim. See `docs/BASELINE_DECISION.md`.

---

## 4. Phase 3B defects recorded

Per the 3C read-set constraint, these were needed by 3C and are recorded rather
than fetched.

1. **Wrong figure, ~50× understated.** `logs/phase3_handoff.md` §7 item 3 states
   the pre-clamp "silently discards the top ~0.03 % of data_t's representable
   range." The correct figure is **1.561 %** (1 023 of 65 536 codes). Corrected
   in §1 above. The handoff line should not be cited.
2. **Missing provenance.** The handoff did not inline the v1 changelog entry
   documenting the clamp's *purpose* (v4.4 "Fix 11": saturation clamp before the
   narrowing cast, to prevent `AP_WRAP` sign-flip). 3C.4 needed it to rule on
   intent versus accident; it was carried from 3B working context instead of
   from the handoff, which is exactly the dependency the handoff was supposed to
   eliminate.
3. **Omitted baseline-critical fact.** The handoff says nothing about the two
   CPU-only screenshots — which network they ran, at what resolution. 3C.2
   requires this. It was recoverable only because `docs/CLAIMS_PROHIBITED.md`
   PR1 happened to be in the read set. Had it not been, 3C.2 would have been
   undecidable.
4. **Missing caveat.** The handoff reports seed42 divergences without noting
   that uniform-random input is *low-energy* for a convolutional feature
   extractor, which bears directly on whether observed ranges bound real
   operation. Supplied in §1 above.
