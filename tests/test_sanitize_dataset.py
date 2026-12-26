import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from evalplus import sanitize


class TestSanitizeDataset(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.samples = Path(tmp.name) / "samples.jsonl"
        self.human = {"task_id": "HumanEval/0", "solution": "def f(): return 1"}
        self.mbpp = {"task_id": "Mbpp/2", "completion": "    return 2"}
        self.human_loader = self.mock("get_human_eval_plus")
        self.human_loader.return_value = {"HumanEval/0": {"entry_point": "f"}}
        self.mbpp_loader = self.mock("get_mbpp_plus")
        self.mbpp_loader.return_value = {
            "Mbpp/2": {"entry_point": "g", "prompt": "def g():"}
        }
        self.mock("sanitize").side_effect = lambda code, entrypoint: code

    def mock(self, name):
        patcher = patch.object(sanitize, name)
        self.addCleanup(patcher.stop)
        return patcher.start()

    def run_script(self, rows, **kwargs):
        self.samples.write_text("".join(json.dumps(row) + "\n" for row in rows))
        sanitize.script(str(self.samples), **kwargs)
        output = self.samples.with_name("samples-sanitized.jsonl")
        return [json.loads(line) for line in output.read_text().splitlines()]

    def test_humaneval_only(self):
        self.mbpp_loader.side_effect = AssertionError("unexpected MBPP+ download")
        rows = self.run_script([self.human], dataset="humaneval")
        self.assertEqual(rows, [self.human])

    def test_mbpp_only(self):
        self.human_loader.side_effect = AssertionError("unexpected HumanEval+ download")
        rows = self.run_script([self.mbpp], dataset="mbpp", mbpp_version="v1")
        self.mbpp_loader.assert_called_once_with(version="v1")
        self.assertEqual(rows[0]["solution"], "def g():\n    return 2")

    def test_default_accepts_mixed_input(self):
        rows = self.run_script([self.human, self.mbpp])
        self.assertEqual([row["task_id"] for row in rows], ["HumanEval/0", "Mbpp/2"])

    def test_wrong_dataset_does_not_overwrite_input(self):
        with self.assertRaises(ValueError):
            self.run_script([self.human, self.mbpp], dataset="humaneval", inplace=True)
        self.assertEqual(len(self.samples.read_text().splitlines()), 2)

    def test_invalid_dataset_fails_before_loading(self):
        with self.assertRaises(ValueError):
            self.run_script([self.human], dataset="typo")
        self.human_loader.assert_not_called()
        self.mbpp_loader.assert_not_called()
