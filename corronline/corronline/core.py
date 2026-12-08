"""Online Pearson correlation coefficient.

The naive expression

    r = (n*sum(x*y) - sum(x)*sum(y)) /
        sqrt((n*sum(x*x) - sum(x)**2) * (n*sum(y*y) - sum(y)**2))

forms raw moments of magnitude O(n**2 * C**2) when the samples carry a large
offset C, then cancels them down to the centered sums of magnitude O(n*spread**2).
The lost digits grow with both C and n -- exactly the "0.98 becomes 0.31, worse
for larger samples" failure described in the task.

``CorrOnline`` avoids the cancellation in two steps, in a single pass:

1. **Translation anchor.** Each sample is reduced by the first value of its
   sequence: ``u_i = x_i - x_0``, ``v_i = y_i - y_0``.  Correlation is
   invariant to translation, and the anchored differences are bounded by the
   data spread instead of the offset.  When a shifted input was built by adding
   a constant to integer-valued samples, the two floats around the anchor are
   within a factor of two (Sterbenz's lemma) / lie on the same binary grid, so
   the subtraction is exact: a shifted run and the unshifted run accumulate
   bit-identical sequences.

2. **Welford moments.** A stable online recurrence keeps the running means of
   ``u``/``v`` and the three centered sums ``Sxx``, ``Syy``, ``Sxy`` (the
   delta-product update never subtracts two large nearly-equal numbers).

Each element of both sequences is read exactly once through indexing, i.e.
``2n`` element accesses for ``n`` aligned pairs (budget: ``6n``).  ``cost()``
reports the exact number of element reads performed by the most recent
``run()``.
"""

import math


class CorrOnline:
    def __init__(self):
        # Number of scalar element accesses performed by the latest run().
        self._cost = 0

    def run(self, arg):
        if not isinstance(arg, (tuple, list)) or len(arg) != 2:
            raise ValueError("run expects a pair (xs, ys) of aligned sequences")
        xs, ys = arg

        try:
            n = len(xs)
            m = len(ys)
        except TypeError:
            raise ValueError("xs and ys must be sequences with a length") from None

        if n == 0 or m == 0:
            raise ValueError("xs and ys must be non-empty")
        if n != m:
            raise ValueError("xs and ys must have the same length")

        accesses = 0
        k = 0
        anchor_x = 0.0
        anchor_y = 0.0

        # Running means of the anchored differences u = x - x0, v = y - y0.
        mean_u = 0.0
        mean_v = 0.0

        # Centered moment sums (Welford accumulators).
        sxx = 0.0
        syy = 0.0
        sxy = 0.0

        for i in range(n):
            x = xs[i]
            y = ys[i]
            accesses += 2

            if k == 0:
                # The first pair defines the translation anchors; its own
                # anchored difference is exactly zero.
                anchor_x = x
                anchor_y = y
                u = 0.0
                v = 0.0
            else:
                u = x - anchor_x
                v = y - anchor_y

            k += 1

            # Welford update for the means and the centered sums of products.
            du = u - mean_u
            dv = v - mean_v
            mean_u += du / k
            mean_v += dv / k

            sxx += du * (u - mean_u)
            syy += dv * (v - mean_v)
            sxy += du * (v - mean_v)

        self._cost = accesses

        denom = math.sqrt(sxx * syy)
        if denom == 0.0:
            # Constant (or otherwise zero-variance) series: the reference
            # convention returns 0.0.
            return [0.0]

        return [float(sxy / denom)]

    def cost(self):
        return self._cost
