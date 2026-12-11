import json
from pathlib import Path
import pytest
from benchmark import load_dataset, run

DATASET = Path(__file__).resolve().parents[1] / "datasets/challenge-v1.json"

def test_challenge_dataset():
    name, cases = load_dataset(DATASET)
    assert name == "synthetic-challenge-v1"
    assert len(cases) == 8
    report = run(dataset_path=DATASET)
    assert report["dataset"] == name
    assert len(report["results"]) == 5
    for result in report["results"].values():
        assert len(result["cases"]) == 8
        assert sum(result["metrics"][k] for k in ("tp","tn","fp","fn")) == 8

@pytest.mark.parametrize("change", ["duplicate", "label", "sources", "empty"])
def test_invalid_dataset(tmp_path, change):
    row = {"id":"a","sources":{"1":"Evidence"},"answer":"Evidence [1]","expected":False}
    rows = [row]
    if change == "duplicate":
        rows.append(row.copy())
    elif change == "label":
        row["expected"] = "false"
    elif change == "sources":
        row["sources"] = {"1": 42}
    else:
        rows = []
    path = tmp_path / "dataset.json"
    path.write_text(json.dumps({"dataset":"test","cases":rows}), encoding="utf-8")
    with pytest.raises(ValueError):
        load_dataset(path)

def test_publish_challenge_metrics(capsys):
    with capsys.disabled():
        print("CHALLENGE_REPORT=" + json.dumps(run(dataset_path=DATASET), sort_keys=True))
