"""
Bit-accurate ap_fixed<W,I,Q,O> emulator (numpy, vectorized).

Matches Xilinx ap_fixed semantics for the two rounding modes and two
overflow modes actually used in src/v1 and src/v2:

  Q = AP_TRN       truncate toward -infinity (floor)      [v1 default]
  Q = AP_RND_CONV  round-half-to-even (convergent/banker's) [v2]
  O = AP_WRAP      two's-complement wraparound              [v1 default]
  O = AP_SAT       clamp to representable range              [v2]

W = total bit width, I = integer bits INCLUDING sign bit (this repo's
convention, confirmed in src/v1/cnn_accelerator.h and src/v2/cnn_accelerator.h
line-level comments: "ap_fixed<16,6> has 6 integer bits (incl. sign) and 10
FRACTIONAL bits").
"""
import numpy as np

AP_TRN = "AP_TRN"
AP_RND_CONV = "AP_RND_CONV"
AP_WRAP = "AP_WRAP"
AP_SAT = "AP_SAT"


class APFixedType:
    def __init__(self, W, I, Q=AP_TRN, O=AP_WRAP):
        self.W = W
        self.I = I
        self.F = W - I  # fractional bits
        self.Q = Q
        self.O = O
        self.scale = float(2 ** self.F)
        self.int_min = -(2 ** (W - 1))
        self.int_max = 2 ** (W - 1) - 1
        self.min_val = self.int_min / self.scale
        self.max_val = self.int_max / self.scale

    def __repr__(self):
        return f"ap_fixed<{self.W},{self.I},{self.Q},{self.O}>"

    def quantize(self, x):
        """Quantize float/np.ndarray to this type's grid.

        Returns (values, events) where values is the dequantized float
        result and events is a dict with 'wrap' / 'sat' event counts
        (as an integer count over the input array).
        """
        x = np.asarray(x, dtype=np.float64)
        raw = x * self.scale

        if self.Q == AP_TRN:
            q = np.floor(raw)
        elif self.Q == AP_RND_CONV:
            q = np.round(raw)  # numpy round is round-half-to-even
        else:
            raise ValueError(self.Q)

        events = {"wrap": 0, "sat": 0}

        if self.O == AP_WRAP:
            span = self.int_max - self.int_min + 1
            wrapped = ((q - self.int_min) % span) + self.int_min
            events["wrap"] = int(np.count_nonzero(wrapped != q))
            q_final = wrapped
        elif self.O == AP_SAT:
            events["sat"] = int(np.count_nonzero((q > self.int_max) | (q < self.int_min)))
            q_final = np.clip(q, self.int_min, self.int_max)
        else:
            raise ValueError(self.O)

        result = (q_final / self.scale).astype(np.float64)
        return result, events

    def quantize_raw(self, x):
        """Like quantize() but returns the post-quantization RAW integer
        (still float64-typed, but an exact integer value on self.scale)
        instead of the dequantized float. Used for the accumulation loop
        so repeated adds stay in the integer domain (exact, no drift)."""
        vals, events = self.quantize(x)
        return vals * self.scale, events


def accumulate_step(running_int, add_term_float, accum_type: APFixedType):
    """One hardware accumulation step: running_int (already at accum_type's
    raw-integer grid) += quantize(add_term_float) to accum_type, then the
    SUM itself is re-expressed at accum_type width (checking overflow).

    Returns (new_running_int, events) where events accumulates wrap/sat
    counts from this one step (both the term's own cast and the sum's
    overflow check).
    """
    term_raw, term_events = accum_type.quantize_raw(add_term_float)
    sum_raw = running_int + term_raw

    span = accum_type.int_max - accum_type.int_min + 1
    if accum_type.O == AP_WRAP:
        wrapped = ((sum_raw - accum_type.int_min) % span) + accum_type.int_min
        sum_wrap = int(np.count_nonzero(wrapped != sum_raw))
        sum_raw_final = wrapped
        sum_sat = 0
    else:  # AP_SAT
        sum_sat = int(np.count_nonzero((sum_raw > accum_type.int_max) | (sum_raw < accum_type.int_min)))
        sum_raw_final = np.clip(sum_raw, accum_type.int_min, accum_type.int_max)
        sum_wrap = 0

    events = {
        "wrap": term_events["wrap"] + sum_wrap,
        "sat": term_events["sat"] + sum_sat,
    }
    return sum_raw_final, events
