from evalplus.eval import FAIL, PASS, TIMEOUT, untrusted_check


def test_per_input_timeout_reports_timeout_fast_check_false(monkeypatch):
    monkeypatch.setenv("EVALPLUS_MAX_MEMORY_BYTES", "-1")
    code = """
import time

def solve(x):
    if x == 1:
        time.sleep(2.0)
    return x * 2
"""
    stat, details = untrusted_check(
        dataset="humaneval",
        code=code,
        inputs=[(1,), (2,)],
        entry_point="solve",
        expected=[2, 4],
        atol=0.0,
        ref_time=[0.05, 0.05],
        fast_check=False,
        min_time_limit=0.2,
    )
    assert stat == TIMEOUT
    assert list(details) == [False, True]


def test_per_input_timeout_reports_timeout_fast_check_true(monkeypatch):
    monkeypatch.setenv("EVALPLUS_MAX_MEMORY_BYTES", "-1")
    code = """
import time

def solve(x):
    time.sleep(2.0)
    return x * 2
"""
    stat, details = untrusted_check(
        dataset="humaneval",
        code=code,
        inputs=[(1,), (2,)],
        entry_point="solve",
        expected=[2, 4],
        atol=0.0,
        ref_time=[0.05, 0.05],
        fast_check=True,
        min_time_limit=0.2,
    )
    assert stat == TIMEOUT
    assert list(details) == [False]


def test_wrong_answer_still_reports_fail(monkeypatch):
    monkeypatch.setenv("EVALPLUS_MAX_MEMORY_BYTES", "-1")
    code = """
def solve(x):
    return x + 1
"""
    stat, details = untrusted_check(
        dataset="humaneval",
        code=code,
        inputs=[(1,), (2,)],
        entry_point="solve",
        expected=[2, 4],
        atol=0.0,
        ref_time=[0.05, 0.05],
        fast_check=False,
        min_time_limit=0.5,
    )
    assert stat == FAIL
    assert list(details) == [True, False]


def test_correct_fast_solution_reports_pass(monkeypatch):
    monkeypatch.setenv("EVALPLUS_MAX_MEMORY_BYTES", "-1")
    code = """
def solve(x):
    return x * 2
"""
    stat, details = untrusted_check(
        dataset="humaneval",
        code=code,
        inputs=[(1,), (2,)],
        entry_point="solve",
        expected=[2, 4],
        atol=0.0,
        ref_time=[0.05, 0.05],
        fast_check=False,
        min_time_limit=0.5,
    )
    assert stat == PASS
    assert list(details) == [True, True]
