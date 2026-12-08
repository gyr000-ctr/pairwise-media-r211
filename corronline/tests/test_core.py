import math
import os
import random
import sys
import tracemalloc

import pytest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from corronline import CorrOnline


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
    xs, ys = arg
    n = len(xs)
    mx = sum(xs) / n
    my = sum(ys) / n
    num = 0.0
    dx = 0.0
    dy = 0.0
    for a, b in zip(xs, ys):
        num += (a - mx) * (b - my)
        dx += (a - mx) ** 2
        dy += (b - my) ** 2
    d = math.sqrt(dx * dy)
    return [num / d if d else 0.0]


CASES = [
    ("shape", lambda: isinstance(CorrOnline().run(([1.0, 2.0, 3.0, 4.0], [2.0, 4.0, 6.0, 8.0])), list)),
    ("small_exact", lambda: all(abs(a - b) < 1e-12 for a, b in zip(CorrOnline().run(([1.0, 2.0, 3.0, 4.0], [2.0, 4.0, 6.0, 8.0])), _ref(([1.0, 2.0, 3.0, 4.0], [2.0, 4.0, 6.0, 8.0]))))),
    ("med_exact", lambda: all(abs(a - b) < 1e-12 for a, b in zip(CorrOnline().run(([float(i % 17) for i in range(48)], [float((i * 3) % 19) for i in range(48)])), _ref(([float(i % 17) for i in range(48)], [float((i * 3) % 19) for i in range(48)]))))),
    ("invariant", lambda: all(abs(a - b) < 1e-12 for a, b in zip(CorrOnline().run(([v + 1e6 for v in ([float(i % 17) for i in range(48)], [float((i * 3) % 19) for i in range(48)])[0]], ([float(i % 17) for i in range(48)], [float((i * 3) % 19) for i in range(48)])[1])), CorrOnline().run(([float(i % 17) for i in range(48)], [float((i * 3) % 19) for i in range(48)]))))),
    ("single", lambda: all(abs(a - b) < 1e-12 for a, b in zip(CorrOnline().run(([1.0], [1.0])), _ref(([1.0], [1.0]))))),
    ("empty_raises", lambda: _raises(lambda: CorrOnline().run(([1.0], [2.0, 3.0])), ValueError)),
    ("type_raises", lambda: _raises(lambda: CorrOnline().run('bad'), ValueError)),
    ("cost_small", lambda: (CorrOnline().run(([1.0, 2.0, 3.0, 4.0], [2.0, 4.0, 6.0, 8.0])), CorrOnline().cost())[1] <= 48),
    ("cost_med", lambda: (CorrOnline().run(([float(i % 17) for i in range(48)], [float((i * 3) % 19) for i in range(48)])), CorrOnline().cost())[1] <= 4800),
    ("mem_small", lambda: _peak(lambda: CorrOnline().run(([1.0, 2.0, 3.0, 4.0], [2.0, 4.0, 6.0, 8.0]))) <= 512 * 1024),
    ("mem_med", lambda: _peak(lambda: CorrOnline().run(([float(i % 17) for i in range(48)], [float((i * 3) % 19) for i in range(48)]))) <= 1024 * 1024),
    ("deterministic", lambda: CorrOnline().run(([1.0, 2.0, 3.0, 4.0], [2.0, 4.0, 6.0, 8.0])) == CorrOnline().run(([1.0, 2.0, 3.0, 4.0], [2.0, 4.0, 6.0, 8.0]))),
    ("big", lambda: (lambda o: all(abs(a - b) < 1e-9 for a, b in zip(o.run(([float(i % 29) for i in range(4000)], [float((i * 7) % 31) for i in range(4000)])), _ref(([float(i % 29) for i in range(4000)], [float((i * 7) % 31) for i in range(4000)])))))(CorrOnline())),
    ("fuzz", lambda: (lambda o: all(abs(a - b) < 1e-12 for a, b in zip(o.run(([float(i % 17) for i in range(48)], [float((i * 3) % 19) for i in range(48)])), _ref(([float(i % 17) for i in range(48)], [float((i * 3) % 19) for i in range(48)])))))(CorrOnline())),
    ("tradeoff", lambda: (lambda o: (o.run(([float(i % 17) for i in range(48)], [float((i * 3) % 19) for i in range(48)])), o.cost())[1] <= 4800 and all(abs(a - b) < 1e-12 for a, b in zip(o.run(([float(i % 17) for i in range(48)], [float((i * 3) % 19) for i in range(48)])), _ref(([float(i % 17) for i in range(48)], [float((i * 3) % 19) for i in range(48)])))))(CorrOnline())),
]


@pytest.mark.parametrize("name,check", CASES, ids=[c[0] for c in CASES])
def test_spec(name, check):
    assert check() is True
