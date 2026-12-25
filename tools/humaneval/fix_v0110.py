"""Prepare corrected HumanEval+ data for #334 from v0.1.10 JSONL files."""

from tools.humaneval.fix_utils import check_id, evolve

# The canonical Newton iteration misses its tolerance on these inputs on
# CPython 3.12 and 3.13. Match by value so subsets, ordering, and differences
# in floating-point summation between Python versions do not change the fix.
_FAILED_COEFFICIENTS = {
    (9450000, 9, -7, 3, 2, 6, 1, -4, -10, 6, 17, -1),
    (9, -6, 20999, 2, 8, -4, -10, 26, 6, 5, -1, 8),
    (
        -300,
        21000,
        -630000,
        9450000,
        -78840000,
        -6,
        -1186740000,
        1935360000,
        -1663750000,
        725760000,
    ),
    (26, 1, -2, 3, -4, 6, -6, 7, 21000, -8, 9, -10),
    (
        -300,
        21000,
        -630001,
        9450000,
        -78840000,
        -8,
        -1186740000,
        1935360000,
        -1663750000,
        725760000,
        9450000,
        -630000,
    ),
    (-1663750000, 10, 10, -1663750001, 26, -1663750001, -1, -1663750001, -1, 26),
    (-3, -2, 3, 3, -6, -3, 5, -6, 37, 3, -630001, -38, 9, -10, 3, -10, 9, 3),
}


def fix(data):
    check_id(data, 32)
    problem = data[32]
    problem["plus_input"] = [
        args
        for args in problem["plus_input"]
        if tuple(args[0]) not in _FAILED_COEFFICIENTS
    ]
    return data


if __name__ == "__main__":
    for suffix in ("", "-Mini", "-NoExtreme"):
        evolve(
            f"HumanEvalPlus{suffix}-v0.1.10.jsonl",
            f"HumanEvalPlus{suffix}-v0.1.11.jsonl",
            fix,
        )
