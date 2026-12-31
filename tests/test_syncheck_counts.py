import io
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

from evalplus.data.utils import write_jsonl
from evalplus.syncheck import script


class SampleCountTests(unittest.TestCase):
    def check_counts(self, counts, minimum):
        tasks = {f"HumanEval/{i}": {} for i in range(len(counts))}
        rows = [
            {"task_id": task_id, "solution": "pass"}
            for task_id, count in zip(tasks, counts)
            for _ in range(count)
        ]
        output = io.StringIO()
        with TemporaryDirectory() as directory:
            path = str(Path(directory) / "samples.jsonl")
            write_jsonl(path, rows)
            with patch("evalplus.data.get_human_eval_plus", return_value=tasks):
                with redirect_stdout(output):
                    script(path, "humaneval", nsample_check=minimum)
        return output.getvalue()

    def test_short_and_missing_tasks_are_incomplete(self):
        report = self.check_counts([0, 1, 2, 3], 2)
        self.assertIn("HumanEval/0 is missing", report)
        self.assertIn("HumanEval/1 only has 1 samples", report)
        self.assertNotIn("HumanEval/3 only has", report)
        self.assertIn("2/4 tasks incomplete", report)

    def test_at_least_the_requested_number_is_complete(self):
        self.assertIn("All 2 tasks complete", self.check_counts([2, 3], 2))

    def test_no_minimum(self):
        self.assertNotIn("only has", self.check_counts([1, 3], None))
