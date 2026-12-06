from evalplus.data.humaneval import _fix_json_lossy_inputs


def test_humaneval_95_integer_key_is_restored():
    stored = [{"p": "pineapple", "5": "banana", "a": "apple"}]  # as saved in JSON
    plus = {
        "HumanEval/95": {"base_input": [[{"a": "apple"}], list(stored), list(stored)]}
    }

    fixed = _fix_json_lossy_inputs(plus)["HumanEval/95"]["base_input"]

    assert fixed[0] == [{"a": "apple"}]  # other inputs untouched
    assert fixed[1] == [{"p": "pineapple", 5: "banana", "a": "apple"}]
    assert fixed[2] == [{"p": "pineapple", 5: "banana", "a": "apple"}]
    assert 5 in fixed[1][0] and "5" not in fixed[1][0]


def test_other_tasks_are_untouched():
    plus = {"HumanEval/0": {"base_input": [[[1.0, 2.0], 0.5]]}}
    assert _fix_json_lossy_inputs(plus) == {
        "HumanEval/0": {"base_input": [[[1.0, 2.0], 0.5]]}
    }
