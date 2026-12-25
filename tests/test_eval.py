import json
import os
import subprocess
import sys

import pytest


@pytest.mark.parametrize("flags", [[], ["-O"]])
def test_output_checks_survive_optimization(flags):
    # Use a fresh interpreter so the evaluator itself is compiled with these flags.
    script = """
import json
from evalplus.eval import untrusted_check

identity = untrusted_check(
    "humaneval", "def identity(x): return x",
    [[1], [2], [1.0000001], [2.1], [[1.0]], [[1.0, 1.0]]],
    "identity", [1, 1, 1.0, 2.0, 1.0, [1.0]], 0, [0.01] * 6,
)
roots = untrusted_check(
    "humaneval", "def find_zero(xs): return 1.0",
    [[[-1, 1]], [[1, 1]]], "find_zero", [1.0, -1.0], 1e-6, [0.01] * 2,
)
print(json.dumps([identity, roots]))
"""
    env = os.environ.copy()
    if sys.platform == "darwin":
        # macOS may reject the default RLIMIT_DATA for these fixed test functions.
        env["EVALPLUS_MAX_MEMORY_BYTES"] = "-1"
    output = subprocess.check_output([sys.executable, *flags, "-c", script], env=env)
    assert json.loads(output) == [
        ["fail", [1, 0, 1, 0, 0, 0]],
        ["fail", [1, 0]],
    ]
