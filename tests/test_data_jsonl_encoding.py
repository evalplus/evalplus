import os
import subprocess
import sys

import pytest


@pytest.mark.parametrize("suffix", [".jsonl", ".jsonl.gz"])
def test_load_solutions_reads_utf8_under_legacy_locale(tmp_path, suffix):
    path = tmp_path / ("solutions" + suffix)
    script = r"""
import gzip
import json
import sys
from pathlib import Path

from evalplus.data.utils import load_solutions

path = Path(sys.argv[1])
solution = "def f():\n    return '\u4e16\u754c \U0001f680'\n"
row = {"task_id": "HumanEval/42", "solution": solution}
data = (json.dumps(row, ensure_ascii=False) + "\n").encode("utf-8")
path.write_bytes(gzip.compress(data) if path.suffix == ".gz" else data)
assert next(load_solutions(str(path)))["solution"] == solution
"""
    subprocess.run(
        [sys.executable, "-c", script, str(path)],
        env={
            **os.environ,
            "LC_ALL": "C",
            "PYTHONCOERCECLOCALE": "0",
            "PYTHONUTF8": "0",
        },
        check=True,
    )


@pytest.mark.parametrize("suffix", [".jsonl", ".jsonl.gz"])
def test_load_solutions_accepts_path_objects(tmp_path, suffix):
    from evalplus.data.utils import load_solutions, write_jsonl

    path = tmp_path / ("solutions" + suffix)
    row = {"task_id": "HumanEval/42", "solution": "def f():\n    return 42\n"}
    write_jsonl(path, [row])
    assert next(load_solutions(path))["solution"] == row["solution"]
