import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from evalplus.evaluate import evaluate


class TestResultPath(unittest.TestCase):
    def test_cached_results_in_jsonl_directory(self):
        self.check_cache("runs.jsonl", "samples.jsonl", "samples.eval_results.json")

    def test_legacy_cache_with_multiple_jsonl_segments(self):
        self.check_cache("runs", "a.jsonl.b.jsonl", "a.jsonl.b_eval_results.json")

    def check_cache(self, directory, filename, result_name):
        with tempfile.TemporaryDirectory() as root:
            folder = Path(root) / directory
            folder.mkdir()
            samples = folder / filename
            samples.touch()
            cached = {"eval": {"HumanEval/0": [{"base_status": "pass"}]}}
            (folder / result_name).write_text(json.dumps(cached))

            with patch(
                "evalplus.evaluate.get_human_eval_plus",
                side_effect=AssertionError("cache miss"),
            ):
                evaluate(dataset="humaneval", samples=str(samples), base_only=True)

            self.assertEqual(set(folder.iterdir()), {samples, folder / result_name})
