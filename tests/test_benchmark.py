"""Exercise every detector through the comparative benchmark in CI."""
from benchmark import run, metrics


def test_metrics_known_matrix():
    result = metrics([(True, True), (True, False), (False, True), (False, False)])
    assert result == dict(tp=1, fp=1, tn=1, fn=1, precision=0.5,
                          recall=0.5, f1=0.5, false_positive_rate=0.5)


def test_benchmark_complete():
    report = run()
    assert set(report["results"]) == {"lexical", "source", "numeric", "entity", "polarity"}
    for result in report["results"].values():
        m = result["metrics"]
        assert len(result["cases"]) == 10
        assert sum(m[k] for k in ("tp", "fp", "tn", "fn")) == 10
        assert all(0 <= m[k] <= 1 for k in ("precision", "recall", "f1", "false_positive_rate"))
    assert report["results"]["polarity"]["metrics"]["recall"] >= report["results"]["lexical"]["metrics"]["recall"]



def test_publish_metrics_to_ci_log(capsys):
    import json
    report = run()
    with capsys.disabled():
        print("BENCHMARK_REPORT=" + json.dumps(report, sort_keys=True))
    assert report["dataset"] == "synthetic-development-v1"
