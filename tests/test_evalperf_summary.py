import json

import pytest


@pytest.mark.parametrize("eligible", [False, True])
def test_evalperf_summary_preserves_unavailable_and_zero_dps(
    tmp_path, monkeypatch, capsys, eligible
):
    pytest.importorskip("cirron")
    from evalplus import evalperf

    task_id = "Mbpp/2"
    samples = tmp_path / "samples.jsonl"
    samples.write_text(
        "\n".join(
            json.dumps({"task_id": task_id, "solution": solution})
            for solution in ["correct", "wrong"]
        )
    )
    monkeypatch.setattr(evalperf, "simple_test_profiler", lambda: None)
    monkeypatch.setattr(evalperf.multiprocessing, "cpu_count", lambda: 2)
    monkeypatch.setattr(
        evalperf, "get_evalplus_data", lambda: ({task_id: {}}, {task_id: {}})
    )
    monkeypatch.setattr(
        evalperf,
        "get_evalperf_data",
        lambda: {task_id: {"reference": ["ref"], "scores": [100]}},
    )
    monkeypatch.setattr(
        evalperf,
        "correctness_worker",
        lambda *args: (
            task_id,
            [
                {"solution": "correct", "pass": True, "profiled": False},
                {"solution": "wrong", "pass": False, "profiled": False},
            ],
        ),
    )

    def fake_perf_worker(task_id, task, result, *args):
        assert eligible, "A below-threshold task should not enter profiling"
        result.update(dps=0, dps_norm=0, n_profiled=1)
        return result

    monkeypatch.setattr(evalperf, "perf_worker", fake_perf_worker)

    evalperf.script(
        samples=str(samples), n_samples=2, min_correct=1 if eligible else 2, parallel=1
    )

    expected = 0 if eligible else None
    brief = json.loads((tmp_path / "samples_evalperf_results.brief.json").read_text())
    assert brief["summary"] == {"dps": expected, "dps_norm": expected, "pass@1": 50}
    full = json.loads((tmp_path / "samples_evalperf_results.json").read_text())
    assert full["eval"][task_id]["pass@1"] == 50
    output = capsys.readouterr().out
    assert "EvalPerf Summary" in output
    if not eligible:
        assert "N/A" in output
        assert "No tasks were profiled" in output
        assert "To visualize win-rates" not in output
