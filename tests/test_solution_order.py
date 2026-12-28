import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from evalplus.data.utils import load_solutions, write_directory


class DirectorySolutionTests(unittest.TestCase):
    def test_round_trip_preserves_numeric_completion_ids(self):
        samples = [
            {"task_id": "HumanEval/0", "solution": f"def f(): return {i}"}
            for i in range(12)
        ]
        with tempfile.TemporaryDirectory() as root:
            write_directory(root, samples)
            files = [f"{i}.py" for i in reversed(range(len(samples)))]
            with patch("os.listdir", side_effect=[["HumanEval_0"], files]):
                loaded = list(load_solutions(root))

            self.assertEqual(
                [row["solution"] for row in loaded],
                [row["solution"] for row in samples],
            )
            write_directory(root, loaded)
            for i, row in enumerate(samples):
                path = Path(root) / "HumanEval_0" / f"{i}.py"
                self.assertEqual(path.read_text(), row["solution"])

    def test_named_solutions_and_unrelated_files(self):
        with tempfile.TemporaryDirectory() as root:
            task = Path(root) / "Mbpp_2"
            task.mkdir()
            files = ["z.py", "notes.txt", "2.py", "a.py", "1.py"]
            for name in files:
                (task / name).write_text(name)
            with patch("os.listdir", side_effect=[[task.name], files]):
                loaded = list(load_solutions(root))

        self.assertEqual(
            [row["solution"] for row in loaded], ["1.py", "2.py", "a.py", "z.py"]
        )
        self.assertEqual({row["task_id"] for row in loaded}, {"Mbpp/2"})
