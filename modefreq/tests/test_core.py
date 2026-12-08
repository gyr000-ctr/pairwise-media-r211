import math
import os
import random
import sys
import tracemalloc

import pytest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from modefreq import ModeFreq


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
    counts = {}
    for v in vals:
        counts[v] = counts.get(v, 0) + 1
    best = None
    for k, c in counts.items():
        if best is None or c > best[1] or (c == best[1] and k < best[0]):
            best = (k, c)
    return [float(best[0]), float(best[1])]


CASES = [
    ("shape", lambda: isinstance(ModeFreq().run([1.0, 2.0, 2.0, 3.0]), list)),
    ("small_exact", lambda: all(abs(a - b) < 1e-12 for a, b in zip(ModeFreq().run([1.0, 2.0, 2.0, 3.0]), _ref([1.0, 2.0, 2.0, 3.0])))),
    ("med_exact", lambda: all(abs(a - b) < 1e-12 for a, b in zip(ModeFreq().run([float(i % 7) for i in range(48)]), _ref([float(i % 7) for i in range(48)])))),
    ("invariant", lambda: ModeFreq().run([v * 2.0 for v in [float(i % 7) for i in range(48)]])[1] == ModeFreq().run([float(i % 7) for i in range(48)])[1]),
    ("single", lambda: all(abs(a - b) < 1e-12 for a, b in zip(ModeFreq().run([3.0]), _ref([3.0])))),
    ("empty_raises", lambda: _raises(lambda: ModeFreq().run([]), ValueError)),
    ("type_raises", lambda: _raises(lambda: ModeFreq().run('bad'), ValueError)),
    ("cost_small", lambda: (ModeFreq().run([1.0, 2.0, 2.0, 3.0]), ModeFreq().cost())[1] <= 12),
    ("cost_med", lambda: (ModeFreq().run([float(i % 7) for i in range(48)]), ModeFreq().cost())[1] <= 12000),
    ("mem_small", lambda: _peak(lambda: ModeFreq().run([1.0, 2.0, 2.0, 3.0])) <= 512 * 1024),
    ("mem_med", lambda: _peak(lambda: ModeFreq().run([float(i % 7) for i in range(48)])) <= 1024 * 1024),
    ("deterministic", lambda: ModeFreq().run([1.0, 2.0, 2.0, 3.0]) == ModeFreq().run([1.0, 2.0, 2.0, 3.0])),
    ("big", lambda: (lambda o: all(abs(a - b) < 1e-9 for a, b in zip(o.run([float(i % 11) for i in range(4000)]), _ref([float(i % 11) for i in range(4000)]))))(ModeFreq())),
    ("fuzz", lambda: (lambda o: all(abs(a - b) < 1e-12 for a, b in zip(o.run([float(i % 7) for i in range(48)]), _ref([float(i % 7) for i in range(48)]))))(ModeFreq())),
    ("tradeoff", lambda: (lambda o: (o.run([float(i % 7) for i in range(48)]), o.cost())[1] <= 12000 and all(abs(a - b) < 1e-12 for a, b in zip(o.run([float(i % 7) for i in range(48)]), _ref([float(i % 7) for i in range(48)]))))(ModeFreq())),
]


@pytest.mark.parametrize("name,check", CASES, ids=[c[0] for c in CASES])
def test_spec(name, check):
    assert check() is True
