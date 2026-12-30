import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

from evalplus import sanitize
from evalplus.data.utils import stream_jsonl, write_jsonl


class SanitizeOutputTests(unittest.TestCase):
    def run_sanitizer(self, path, inplace=False):
        dataset = {"HumanEval/0": {"entry_point": "f"}}
        with patch.object(
            sanitize, "get_human_eval_plus", return_value=dataset
        ), patch.object(sanitize, "get_mbpp_plus", return_value={}), patch.object(
            sanitize, "sanitize", return_value="def f(): pass"
        ):
            sanitize.script(str(path), inplace=inplace)

    def test_default_preserves_original_samples(self):
        for name, output in (
            ("answers", "answers-sanitized.jsonl"),
            ("answers.ndjson", "answers.ndjson-sanitized.jsonl"),
            ("answers.gz", "answers-sanitized.jsonl.gz"),
            ("answers.jsonl", "answers-sanitized.jsonl"),
            ("answers.jsonl.gz", "answers-sanitized.jsonl.gz"),
        ):
            with self.subTest(name=name), TemporaryDirectory() as directory:
                path = Path(directory) / name
                write_jsonl(str(path), [{"task_id": "HumanEval/0", "solution": "raw"}])
                original = path.read_bytes()
                self.run_sanitizer(path)
                self.assertEqual(path.read_bytes(), original)
                self.assertEqual(
                    list(stream_jsonl(str(path.with_name(output)))),
                    [{"task_id": "HumanEval/0", "solution": "def f(): pass"}],
                )

    def test_explicit_inplace_still_updates_input(self):
        with TemporaryDirectory() as directory:
            path = Path(directory) / "answers"
            write_jsonl(str(path), [{"task_id": "HumanEval/0", "solution": "raw"}])
            self.run_sanitizer(path, inplace=True)
            self.assertEqual(
                list(stream_jsonl(str(path)))[0]["solution"], "def f(): pass"
            )
