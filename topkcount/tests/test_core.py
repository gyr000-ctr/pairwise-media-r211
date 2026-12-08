import math
import os
import random
import sys
import tracemalloc

import pytest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from topkcount import TopKCount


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


def _ref(arg):
    vals, k = arg
    counts = {}
    for v in vals:
        counts[v] = counts.get(v, 0) + 1
    items = sorted(counts.items(), key=lambda kv: (-kv[1], kv[0]))[:k]
    out = []
    for _, c in items:
        out.append(float(c))
    return out


CASES = [
    ("shape", lambda: isinstance(TopKCount().run(([1.0, 2.0, 2.0, 3.0], 2)), list)),
    ("small_exact", lambda: all(abs(a - b) < 1e-12 for a, b in zip(TopKCount().run(([1.0, 2.0, 2.0, 3.0], 2)), _ref(([1.0, 2.0, 2.0, 3.0], 2))))),
    ("med_exact", lambda: all(abs(a - b) < 1e-12 for a, b in zip(TopKCount().run(([float(i % 9) for i in range(48)], 3)), _ref(([float(i % 9) for i in range(48)], 3))))),
    ("invariant", lambda: TopKCount().run(([v * 2.0 for v in ([float(i % 9) for i in range(48)], 3)[0]], ([float(i % 9) for i in range(48)], 3)[1])) == TopKCount().run(([float(i % 9) for i in range(48)], 3))),
    ("single", lambda: all(abs(a - b) < 1e-12 for a, b in zip(TopKCount().run(([3.0], 1)), _ref(([3.0], 1))))),
    ("empty_raises", lambda: _raises(lambda: TopKCount().run(([], 1)), ValueError)),
    ("type_raises", lambda: _raises(lambda: TopKCount().run('bad'), ValueError)),
    ("cost_small", lambda: (TopKCount().run(([1.0, 2.0, 2.0, 3.0], 2)), TopKCount().cost())[1] <= 14),
    ("cost_med", lambda: (TopKCount().run(([float(i % 9) for i in range(48)], 3)), TopKCount().cost())[1] <= 12000),
    ("mem_small", lambda: _peak(lambda: TopKCount().run(([1.0, 2.0, 2.0, 3.0], 2))) <= 512 * 1024),
    ("mem_med", lambda: _peak(lambda: TopKCount().run(([float(i % 9) for i in range(48)], 3))) <= 1024 * 1024),
    ("deterministic", lambda: TopKCount().run(([1.0, 2.0, 2.0, 3.0], 2)) == TopKCount().run(([1.0, 2.0, 2.0, 3.0], 2))),
    ("big", lambda: (lambda o: all(abs(a - b) < 1e-9 for a, b in zip(o.run(([float(i % 13) for i in range(4000)], 5)), _ref(([float(i % 13) for i in range(4000)], 5)))))(TopKCount())),
    ("fuzz", lambda: (lambda o: all(abs(a - b) < 1e-12 for a, b in zip(o.run(([float(i % 9) for i in range(48)], 3)), _ref(([float(i % 9) for i in range(48)], 3)))))(TopKCount())),
    ("tradeoff", lambda: (lambda o: (o.run(([float(i % 9) for i in range(48)], 3)), o.cost())[1] <= 12000 and all(abs(a - b) < 1e-12 for a, b in zip(o.run(([float(i % 9) for i in range(48)], 3)), _ref(([float(i % 9) for i in range(48)], 3)))))(TopKCount())),
]


@pytest.mark.parametrize("name,check", CASES, ids=[c[0] for c in CASES])
def test_spec(name, check):
    assert check() is True
