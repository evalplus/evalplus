"""Switching MBPP+ version must not reprint a score from another dataset hash."""

import json
import os
import subprocess
import sys
import textwrap


REPRO = textwrap.dedent(
    """
    import hashlib
    import json
    import os
    from pathlib import Path

    cache = Path(os.environ["EVALPLUS_TEST_CACHE"])
    cache.mkdir(parents=True, exist_ok=True)

    import evalplus.data.utils as utils
    import evalplus.evaluate as evaluate_mod

    utils.CACHE_DIR = str(cache)
    evaluate_mod.CACHE_DIR = str(cache)

    from evalplus.evaluate import evaluate

    task = {
        "task_id": "Mbpp/999",
        "prompt": "def magnitude(x):\\n",
        "canonical_solution": "    return abs(x)\\n",
        "entry_point": "magnitude",
        "contract": "",
        "base_input": [[2]],
        "atol": 0,
    }
    paths = {}
    for version, inputs in [("local-v1", [[3]]), ("local-v2", [[3], [-4]])]:
        path = cache / f"MbppPlus-{version}.jsonl"
        path.write_text(json.dumps(dict(task, plus_input=inputs)) + "\\n")
        paths[version] = path

    Path("samples.jsonl").write_text(
        json.dumps(
            {
                "task_id": task["task_id"],
                "solution": "def magnitude(x):\\n    return x\\n",
            }
        )
        + "\\n"
    )

    seed_version = os.environ["EVALPLUS_SEED_VERSION"]
    seed_hash = hashlib.md5(paths[seed_version].read_bytes()).hexdigest()
    Path("samples.eval_results.json").write_text(
        json.dumps(
            {
                "date": "2026-12-14 00:00",
                "hash": seed_hash,
                "eval": {
                    "Mbpp/999": [
                        {
                            "task_id": "Mbpp/999",
                            "solution": "def magnitude(x):\\n    return x\\n",
                            "base_status": "pass",
                            "plus_status": "pass",
                            "base_fail_tests": [],
                            "plus_fail_tests": [],
                        }
                    ]
                },
            }
        )
    )
    Path("seed_hash.txt").write_text(seed_hash)

    def main():
        evaluate(dataset="mbpp", samples="samples.jsonl", parallel=1, version="local-v2")

    if __name__ == "__main__":
        main()
    """
)


def _run(tmp_path, seed_version: str):
    script = tmp_path / "repro.py"
    script.write_text(REPRO)
    env = os.environ.copy()
    env["EVALPLUS_TEST_CACHE"] = str(tmp_path / "cache")
    env["EVALPLUS_SEED_VERSION"] = seed_version
    proc = subprocess.run(
        [sys.executable, str(script)],
        cwd=tmp_path,
        env=env,
        capture_output=True,
        text=True,
        check=False,
        timeout=120,
    )
    assert proc.returncode == 0, proc.stderr
    plus_scores = []
    want_plus = False
    for line in proc.stdout.splitlines():
        if line.startswith("mbpp+ "):
            want_plus = True
            continue
        if want_plus and line.startswith("pass@1:"):
            plus_scores.append(line.split(":", 1)[1].strip())
            want_plus = False
    saved = json.loads((tmp_path / "samples.eval_results.json").read_text())
    return proc.stdout, plus_scores, saved, (tmp_path / "seed_hash.txt").read_text()


def test_same_dataset_hash_still_reuses_saved_results(tmp_path):
    stdout, plus_scores, saved, seed_hash = _run(tmp_path, "local-v2")
    assert "Load from previous results from samples.eval_results.json" in stdout
    assert plus_scores == ["1.000"]
    assert saved["hash"] == seed_hash


def test_mbpp_version_switch_does_not_reuse_score(tmp_path):
    stdout, plus_scores, saved, seed_hash = _run(tmp_path, "local-v1")
    assert "Not reusing samples.eval_results.json" in stdout
    assert plus_scores == ["0.000"], stdout
    assert saved["hash"] == seed_hash
    assert saved["eval"]["Mbpp/999"][0]["plus_status"] == "pass"
    versioned = list(tmp_path.glob("samples.eval_results.local-v2.*.json"))
    assert len(versioned) == 1
    assert json.loads(versioned[0].read_text())["hash"] != seed_hash
