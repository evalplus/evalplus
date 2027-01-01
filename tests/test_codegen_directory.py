import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import Mock, patch

from evalplus.codegen import codegen


class DirectoryCodegenTests(unittest.TestCase):
    def setUp(self):
        directory = TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.target = Path(directory.name) / "samples"
        self.raw = Path(directory.name) / "samples.raw"
        self.model = Mock()
        self.model.is_direct_completion.return_value = False
        self.model.codegen.return_value = ["raw completion"]
        self.dataset = {"HumanEval/0": {"prompt": "def f():", "entry_point": "f"}}

    def generate(self, count):
        with patch("evalplus.codegen.sanitize", return_value="clean completion"):
            codegen(str(self.target), self.model, self.dataset, n_samples=count)

    def test_first_run_writes_both_versions(self):
        self.generate(1)
        self.assertEqual(
            (self.target / "HumanEval_0/0.py").read_text(), "clean completion"
        )
        self.assertEqual((self.raw / "HumanEval_0/0.py").read_text(), "raw completion")

    def test_resume_appends_without_overwriting_raw_sample(self):
        task = "HumanEval_0"
        for root in (self.target, self.raw):
            (root / task).mkdir(parents=True)
            (root / task / "0.py").write_text("original")
        self.generate(2)
        self.assertEqual((self.raw / task / "0.py").read_text(), "original")
        self.assertEqual((self.raw / task / "1.py").read_text(), "raw completion")
        self.model.codegen.assert_called_once()
