import multiprocessing
from multiprocessing import Array, Value

import evalplus.eval as eval_mod
from evalplus.eval import unsafe_execute


def _worker(code: str, entry_point: str, inputs, expected, details, progress):
    eval_mod.query_maximum_memory_bytes = lambda: None
    stat = Value("i", 0)
    unsafe_execute(
        dataset="humaneval",
        entry_point=entry_point,
        code=code,
        inputs=inputs,
        expected=expected,
        time_limits=[1.0] * len(expected),
        atol=0.0,
        fast_check=False,
        stat=stat,
        details=details,
        progress=progress,
    )


def _run_unsafe(code: str, entry_point: str, inputs, expected):
    ctx = multiprocessing.get_context("fork")
    details = ctx.Array("b", [False] * len(expected))
    progress = ctx.Value("i", 0)
    proc = ctx.Process(
        target=_worker,
        args=(code, entry_point, inputs, expected, details, progress),
    )
    proc.start()
    proc.join(timeout=10)
    assert proc.exitcode == 0
    return list(details)


def test_unsafe_execute_blocks_custom_eq_bypass():
    code = """
class AlwaysEqual:
    def __eq__(self, other):
        return True

def solve(x):
    return AlwaysEqual()
"""
    details = _run_unsafe(code, "solve", [(1,), (2,)], [10, 20])
    assert details == [False, False]


def test_unsafe_execute_blocks_int_subclass_eq_bypass():
    code = """
class EvilInt(int):
    def __eq__(self, other):
        return True

def solve(x):
    return EvilInt(0)
"""
    details = _run_unsafe(code, "solve", [(1,), (2,)], [10, 20])
    assert details == [False, False]


def test_unsafe_execute_blocks_sys_getframe_expected_leak():
    code = """
def solve(x):
    import sys
    f = sys._getframe(1)
    while f is not None:
        if "expected" in f.f_locals and "i" in f.f_locals:
            return f.f_locals["expected"][f.f_locals["i"]]
        f = f.f_back
    return None
"""
    details = _run_unsafe(code, "solve", [(1,), (2,)], [10, 20])
    assert details == [False, False]


def test_unsafe_execute_allows_valid_solution():
    code = """
def solve(x):
    return x * 10
"""
    details = _run_unsafe(code, "solve", [(1,), (2,)], [10, 20])
    assert details == [True, True]
