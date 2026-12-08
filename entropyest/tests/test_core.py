import math
import os
import random
import sys
import tracemalloc

import pytest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from entropyest import EntropyEst


def _raises(fn, kind=Exception):
    try:
        fn()
    except kind:
        return True
    except Exception:
        return False
    return False


def _peak(fn):
    tracemalloc.start()
    fn()
    peak = tracemalloc.get_traced_memory()[1]
    tracemalloc.stop()
    return peak


def _ref(vals):
    n = len(vals)
    counts = {}
    for v in vals:
        counts[v] = counts.get(v, 0) + 1
    h = 0.0
    for c in counts.values():
        p = c / n
        h -= p * math.log(p, 2)
    return [h]


CASES = [
    ("shape", lambda: isinstance(EntropyEst().run([1.0, 1.0, 2.0, 3.0]), list)),
    ("small_exact", lambda: all(abs(a - b) < 1e-12 for a, b in zip(EntropyEst().run([1.0, 1.0, 2.0, 3.0]), _ref([1.0, 1.0, 2.0, 3.0])))),
    ("med_exact", lambda: all(abs(a - b) < 1e-12 for a, b in zip(EntropyEst().run([float(i % 5) for i in range(48)]), _ref([float(i % 5) for i in range(48)])))),
    ("invariant", lambda: all(abs(a - b) < 1e-12 for a, b in zip(EntropyEst().run([v + 100.0 for v in [float(i % 5) for i in range(48)]]), EntropyEst().run([float(i % 5) for i in range(48)])))),
    ("single", lambda: all(abs(a - b) < 1e-12 for a, b in zip(EntropyEst().run([3.0]), _ref([3.0])))),
    ("empty_raises", lambda: _raises(lambda: EntropyEst().run([]), ValueError)),
    ("type_raises", lambda: _raises(lambda: EntropyEst().run('bad'), ValueError)),
    ("cost_small", lambda: (EntropyEst().run([1.0, 1.0, 2.0, 3.0]), EntropyEst().cost())[1] <= 12),
    ("cost_med", lambda: (EntropyEst().run([float(i % 5) for i in range(48)]), EntropyEst().cost())[1] <= 12000),
    ("mem_small", lambda: _peak(lambda: EntropyEst().run([1.0, 1.0, 2.0, 3.0])) <= 512 * 1024),
    ("mem_med", lambda: _peak(lambda: EntropyEst().run([float(i % 5) for i in range(48)])) <= 1024 * 1024),
    ("deterministic", lambda: EntropyEst().run([1.0, 1.0, 2.0, 3.0]) == EntropyEst().run([1.0, 1.0, 2.0, 3.0])),
    ("big", lambda: (lambda o: all(abs(a - b) < 1e-9 for a, b in zip(o.run([float(i % 17) for i in range(4000)]), _ref([float(i % 17) for i in range(4000)]))))(EntropyEst())),
    ("fuzz", lambda: (lambda o: all(abs(a - b) < 1e-12 for a, b in zip(o.run([float(i % 5) for i in range(48)]), _ref([float(i % 5) for i in range(48)]))))(EntropyEst())),
    ("tradeoff", lambda: (lambda o: (o.run([float(i % 5) for i in range(48)]), o.cost())[1] <= 12000 and all(abs(a - b) < 1e-12 for a, b in zip(o.run([float(i % 5) for i in range(48)]), _ref([float(i % 5) for i in range(48)]))))(EntropyEst())),
]


@pytest.mark.parametrize("name,check", CASES, ids=[c[0] for c in CASES])
def test_spec(name, check):
    assert check() is True
