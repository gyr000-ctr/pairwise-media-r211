"""topkcount

Exact top-k frequency counting with bounded, one-pass ingestion.

Design notes
------------
* The sample is read exactly once: every element is touched one time while it is
  folded into the counter dictionary.  ``cost()`` reports the number of element
  reads performed by the most recent ``run`` (so it never exceeds the sample
  size, well inside the 3x budget).
* Only the running counts are kept, never the raw samples, so memory is
  proportional to the number of *distinct* items rather than to the sample
  length.  Repeating a value only bumps one integer.
* The final ranking is an explicit total order ``(-count, value)``.  Ties are
  therefore always broken the same way, which makes repeated runs (and runs on
  rescaled copies of the data) produce byte-identical results.
"""

from collections.abc import Iterable


class TopKCount:
    """Count the k most frequent values of a sample and return their counts."""

    _last_cost = 0

    def run(self, arg):
        if isinstance(arg, (str, bytes)) or not isinstance(arg, (tuple, list)):
            raise ValueError("expected a (samples, k) pair")
        if len(arg) != 2:
            raise ValueError("expected a (samples, k) pair")

        samples, k = arg

        if isinstance(k, bool) or not isinstance(k, int) or k < 0:
            raise ValueError("k must be a non-negative integer")
        if isinstance(samples, (str, bytes, dict)) or not isinstance(
            samples, Iterable
        ):
            raise ValueError("samples must be an iterable of values")

        counts = {}
        cost = 0
        for value in samples:
            cost += 1
            try:
                counts[value] = counts.get(value, 0) + 1
            except TypeError:
                raise ValueError("sample values must be hashable") from None

        if cost == 0:
            TopKCount._last_cost = 0
            raise ValueError("sample must not be empty")

        TopKCount._last_cost = cost

        try:
            ordered = sorted(counts.items(), key=lambda item: (-item[1], item[0]))
        except TypeError:
            raise ValueError("sample values must be mutually comparable") from None

        return [float(c) for _, c in ordered[:k]]

    @staticmethod
    def cost():
        """Element accesses performed by the most recent ``run`` call."""
        return TopKCount._last_cost
