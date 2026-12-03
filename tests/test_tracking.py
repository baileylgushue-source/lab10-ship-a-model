from stationwatch.tracking import best_run, log_run, read_runs


def test_run_tracking(tmp_path):
    run1 = {"metrics": {"f1": 0.60}}
    run2 = {"metrics": {"f1": 0.75}}

    log_run(run1, tmp_path)
    log_run(run2, tmp_path)

    assert read_runs(tmp_path) == [run1, run2]
    assert best_run(tmp_path) == run2
