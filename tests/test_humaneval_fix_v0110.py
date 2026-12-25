from copy import deepcopy

from tools.humaneval.fix_v0110 import fix


def test_remove_failing_polynomials_by_value():
    bad = [[9, -6, 20999, 2, 8, -4, -10, 26, 6, 5, -1, 8]]
    first, second = [[1, 2]], [[-6, 11, -6, 1]]
    data = [{"task_id": f"HumanEval/{i}", "plus_input": [bad]} for i in range(33)]
    data[32].update(base_input=[bad], plus_input=[first, bad, second])
    expected = deepcopy(data)
    expected[32]["plus_input"] = [first, second]

    assert fix(data) == expected
    assert fix(data) == expected


def test_unaffected_subset():
    data = [{} for _ in range(32)] + [
        {"task_id": "HumanEval/32", "plus_input": [[[1, 2]]]}
    ]
    expected = deepcopy(data)
    assert fix(data) == expected
