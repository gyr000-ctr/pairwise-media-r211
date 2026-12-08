"""entropyest"""

import math


class EntropyEst:
    def __init__(self):
        self._cost = 0

    def run(self, arg):
        if not isinstance(arg, (list, tuple)):
            raise ValueError("input must be a list of numbers")
        if len(arg) == 0:
            raise ValueError("input must be non-empty")

        counts = {}
        n = 0
        for v in arg:
            if isinstance(v, bool) or not isinstance(v, (int, float)):
                raise ValueError("all elements must be numbers")
            x = float(v)
            if math.isnan(x) or math.isinf(x):
                raise ValueError("elements must be finite")
            counts[x] = counts.get(x, 0) + 1
            n += 1

        self._cost += n  # one access per element

        h = 0.0
        for c in counts.values():
            p = c / n
            h -= p * math.log2(p)
        return [h]

    def cost(self):
        return self._cost
