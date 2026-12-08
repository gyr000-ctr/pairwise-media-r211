import math
import os
import sys
import tracemalloc

import pytest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from ewma import EwmaBias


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
    vals, alpha = arg
    out = []
    acc = 0.0
    w = 0.0
    for v in vals:
        acc = alpha * v + (1.0 - alpha) * acc
        w = alpha + (1.0 - alpha) * w
        out.append(acc / w)
    return out


CASES = [
    ("shape", lambda: isinstance(EwmaBias().run(([1.0, 2.0, 3.0, 4.0], 0.5)), list)),
    ("small_exact", lambda: all(abs(a - b) < 1e-12 for a, b in zip(EwmaBias().run(([1.0, 2.0, 3.0, 4.0], 0.5)), _ref(([1.0, 2.0, 3.0, 4.0], 0.5))))),
    ("med_exact", lambda: all(abs(a - b) < 1e-12 for a, b in zip(EwmaBias().run(([float(i % 13) for i in range(48)], 0.3)), _ref(([float(i % 13) for i in range(48)], 0.3))))),
    ("prefix4", lambda: all(abs(a - b) < 1e-12 for a, b in zip(EwmaBias().run(([float(i % 13) for i in range(48)], 0.3))[:4], _ref(([float(i % 13) for i in range(48)], 0.3))[:4]))),
    ("single", lambda: all(abs(a - b) < 1e-12 for a, b in zip(EwmaBias().run(([5.0], 0.5)), _ref(([5.0], 0.5))))),
    ("empty_raises", lambda: _raises(lambda: EwmaBias().run(([], 0.5)), ValueError)),
    ("type_raises", lambda: _raises(lambda: EwmaBias().run('bad'), ValueError)),
    ("cost_small", lambda: (EwmaBias().run(([1.0, 2.0, 3.0, 4.0], 0.5)), EwmaBias().cost())[1] <= 12),
    ("cost_med", lambda: (EwmaBias().run(([float(i % 13) for i in range(48)], 0.3)), EwmaBias().cost())[1] <= 12000),
    ("mem_small", lambda: _peak(lambda: EwmaBias().run(([1.0, 2.0, 3.0, 4.0], 0.5))) <= 524288),
    ("mem_med", lambda: _peak(lambda: EwmaBias().run(([float(i % 13) for i in range(48)], 0.3))) <= 524288),
    ("deterministic", lambda: EwmaBias().run(([1.0, 2.0, 3.0, 4.0], 0.5)) == EwmaBias().run(([1.0, 2.0, 3.0, 4.0], 0.5))),
    ("big", lambda: (lambda o: all(abs(a - b) < 1e-9 for a, b in zip(o.run(([float(i % 7) for i in range(4000)], 0.1)), _ref(([float(i % 7) for i in range(4000)], 0.1)))))(EwmaBias())),
    ("fuzz", lambda: (lambda o: all(abs(a - b) < 1e-12 for a, b in zip(o.run(([float(i % 13) for i in range(48)], 0.3)), _ref(([float(i % 13) for i in range(48)], 0.3)))))(EwmaBias())),
    ("invariant", lambda: abs(EwmaBias().run(([7.0] * 5, 0.5))[2] - 7.0) < 1e-12),
]


@pytest.mark.parametrize("name,check", CASES, ids=[c[0] for c in CASES])
def test_spec(name, check):
    assert check() is True
