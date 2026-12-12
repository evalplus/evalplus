import json

import pytest

from evalplus.evaluate import evaluate


def write_cached_results(tmp_path, plus_status):
    samples = tmp_path / "samples.jsonl"
    samples.touch()
    cache = tmp_path / "samples.eval_results.json"
    cache.write_text(
        json.dumps(
            {"eval": {"Mbpp/2": [{"base_status": "pass", "plus_status": plus_status}]}}
        )
    )
    return str(samples), cache


def test_full_evaluation_rejects_base_only_cache(tmp_path, capsys):
    samples, cache = write_cached_results(tmp_path, None)
    before = cache.read_bytes()

    with pytest.raises(ValueError, match=r"--i-just-wanna-run"):
        evaluate("mbpp", samples=samples)

    assert "(base + extra tests)" not in capsys.readouterr().out
    assert cache.read_bytes() == before


@pytest.mark.parametrize(
    ("base_only", "plus_status", "contains_plus"),
    [(True, None, False), (False, "pass", True), (False, "fail", True)],
)
def test_evaluation_reuses_compatible_cache(
    tmp_path, capsys, base_only, plus_status, contains_plus
):
    samples, _ = write_cached_results(tmp_path, plus_status)

    evaluate("mbpp", samples=samples, base_only=base_only)

    output = capsys.readouterr().out
    assert "(base tests)" in output
    assert ("(base + extra tests)" in output) == contains_plus
