import json
from pathlib import Path
from benchmark import run

def test_relation_benchmark(capsys):
    path = Path(__file__).resolve().parents[1] / "datasets/challenge-v1.json"
    baseline = run(dataset_path=path, extended=True)
    report = run(dataset_path=path, extended=True, relations=True)
    assert len(report["results"]) == 7
    for name, result in baseline["results"].items():
        assert report["results"][name] == result
    cases = {r["id"]: r for r in report["results"]["relations"]["cases"]}
    assert cases["causal_invention"]["flagged"]
    assert cases["modality"]["flagged"]
    assert all(r["expected"] == r["flagged"] for r in cases.values())
    with capsys.disabled():
        print("RELATION_REPORT=" + json.dumps(report, sort_keys=True))
