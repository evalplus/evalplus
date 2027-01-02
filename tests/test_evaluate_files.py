import unittest
from multiprocessing import Array
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

from evalplus.eval import FAIL, PASS, evaluate_files


class EvaluateFilesTest(unittest.TestCase):
    def test_returns_details_in_numeric_file_order(self):
        # untrusted_check slices a shared byte array at the completed test count.
        failed = Array("b", [0, 0])
        passed = Array("b", [1, 1])
        with TemporaryDirectory() as folder:
            files = [Path(folder) / name for name in ("10.py", "2.py")]
            for path in files:
                path.write_text(path.stem)

            with patch("evalplus.eval.untrusted_check") as check:
                check.side_effect = [(FAIL, failed[:1]), (PASS, passed[:2])]
                results = evaluate_files(
                    "humaneval",
                    list(map(str, files)),
                    [[1], [2]],
                    [1, 2],
                    "f",
                    0,
                    [0.1, 0.1],
                    fast_check=True,
                )

        self.assertEqual([call.args[1] for call in check.call_args_list], ["2", "10"])
        self.assertEqual(results, [(FAIL, [False]), (PASS, [True, True])])
        self.assertIs(results[0][1][0], False)
