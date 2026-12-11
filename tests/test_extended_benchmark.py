import json
from pathlib import Path
from benchmark import run

def test_extended_challenge(capsys):
    path = Path(__file__).resolve().parents[1] / "datasets/challenge-v1.json"
    baseline = run(dataset_path=path)
    extended = run(dataset_path=path, extended=True)
    assert len(extended["results"]) == 6
    for name, result in baseline["results"].items():
        assert extended["results"][name] == result
    result = extended["results"]["state_evidence"]
    cases = {row["id"]: row["flagged"] for row in result["cases"]}
    assert cases["temporal_shift"]
    assert cases["unsupported_state"]
    assert not cases["valid_negation"]
    with capsys.disabled():
        print("EXTENDED_REPORT=" + json.dumps(extended, sort_keys=True))

def test_extended_development_preserves_baselines():
    baseline = run()
    extended = run(extended=True)
    assert len(extended["results"]) == 6
    for name, result in baseline["results"].items():
        assert extended["results"][name] == result
