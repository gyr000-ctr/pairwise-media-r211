"""modefreq

Exact mode statistics for float samples.

The float value itself is the sole counting key: no quantization, binning,
or rounding is performed, so scaling or translating every sample by the same
amount cannot change which samples compare equal and therefore cannot change
the answer (assuming the transform itself preserves distinctness, exactly as
the reference dict-based count does).
"""


class ModeFreq:
    def __init__(self):
        self._cost = 0

    def run(self, arg):
        if not isinstance(arg, list) or len(arg) == 0:
            raise ValueError("arg must be a non-empty list of samples")

        # Reset the access counter for each run.
        self._cost = 0

        # Pass 1: exact frequencies. Each sample is read exactly once, and the
        # raw float (never a rounded/binned derivative) is the dict key.
        counts = {}
        for v in arg:
            self._cost += 1
            counts[v] = counts.get(v, 0) + 1

        # Pass 2: pick the most frequent key, breaking ties on the smallest
        # key. The float participates only as an exact key and an exact
        # ordering term here, matching the reference statistics one-for-one.
        best_key = None
        best_count = 0
        for k, c in counts.items():
            self._cost += 1
            if best_key is None or c > best_count or (c == best_count and k < best_key):
                best_key = k
                best_count = c

        return [float(best_key), float(best_count)]

    def cost(self):
        return self._cost
