"""Reproducible synthetic comparison; flagged is the positive class."""
import json
import argparse
from pathlib import Path
from detector import evaluate_answer
from source_screen import screen
from numeric_screen import screen_numbers
from entity_screen import screen_entities
from polarity_screen import screen_polarity

# Development fixtures, not an independent or representative test set.
CASES = [
    ("valid", {"1": "The valve is open."}, "The valve is open [1].", False),
    ("negation", {"1": "The valve is open."}, "The valve is not open [1].", True),
    ("unknown_id", {"1": "Water freezes."}, "Water freezes [999].", True),
    ("quantity", {"1": "Tank A holds 100 liters."}, "Tank A holds 900 liters [1].", True),
    ("entity", {"1": "Tank A holds 100 liters. Tank B holds 900 liters."}, "Tank A holds 900 liters [1].", True),
    ("valid_quantity", {"1": "Tank A holds 100 liters."}, "Tank A holds 100 liters [1].", False),
    ("paraphrase", {"1": "The device stopped operating."}, "Equipment ceased functioning [1].", False),
    ("missing_citation", {"1": "Water freezes."}, "Water freezes.", True),
    ("opposite", {"1": "The valve is open."}, "The valve is closed [1].", True),
    ("valid_state", {"1": "The service is active."}, "The service is active [1].", False),
]

def metrics(rows):
    tp = sum(expected and observed for expected, observed in rows)
    fp = sum(not expected and observed for expected, observed in rows)
    tn = sum(not expected and not observed for expected, observed in rows)
    fn = sum(expected and not observed for expected, observed in rows)
    ratio = lambda a, b: a / b if b else 0.0
    return dict(tp=tp, fp=fp, tn=tn, fn=fn,
                precision=ratio(tp, tp+fp), recall=ratio(tp, tp+fn),
                f1=ratio(2*tp, 2*tp+fp+fn), false_positive_rate=ratio(fp, fp+tn))

def load_dataset(path):
    payload = json.loads(Path(path).read_text(encoding="utf-8"))
    dataset = payload["dataset"]
    if not isinstance(dataset, str) or not dataset.strip():
        raise ValueError("dataset name must be nonempty")
    cases = []
    seen = set()
    for row in payload["cases"]:
        i, s, a, e = (row[k] for k in ("id", "sources", "answer", "expected"))
        if not isinstance(i, str) or not i.strip() or i in seen:
            raise ValueError("case IDs must be unique nonempty strings")
        if not isinstance(s, dict) or not all(isinstance(k, str) and isinstance(v, str) for k, v in s.items()):
            raise ValueError("sources must map strings to strings")
        if not isinstance(a, str) or type(e) is not bool:
            raise ValueError("invalid answer or expected label")
        seen.add(i)
        cases.append((i, s, a, e))
    if not cases:
        raise ValueError("dataset must contain cases")
    return dataset, cases

def run(threshold=0.5, dataset_path=None, *, extended=False, relations=False):
    dataset, cases = ("synthetic-development-v1", CASES) if dataset_path is None else load_dataset(dataset_path)
    methods = {
        "lexical": lambda a, s: evaluate_answer(" ".join(s.values()), a, threshold)[0],
        "source": lambda a, s: screen(a, s, threshold).flagged,
        "numeric": lambda a, s: screen_numbers(a, s, threshold).flagged,
        "entity": lambda a, s: screen_entities(a, s, threshold).flagged,
        "polarity": lambda a, s: screen_polarity(a, s, threshold).flagged,
    }
    if extended:
        from state_evidence_screen import screen_state_evidence
        methods["state_evidence"] = lambda a, s: screen_state_evidence(a, s, threshold).flagged
    if relations:
        from relation_screen import screen_relations
        methods["relations"] = lambda a, s: screen_relations(a, s, threshold).flagged
    results = {}
    for name, method in methods.items():
        rows = [{"id": i, "expected": e, "flagged": method(a, s)} for i,s,a,e in cases]
        results[name] = {"metrics": metrics([(r["expected"], r["flagged"]) for r in rows]), "cases": rows}
    return {"dataset": dataset, "threshold": threshold, "results": results}

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--dataset", type=Path)
    parser.add_argument("--threshold", type=float, default=0.5)
    parser.add_argument("--extended", action="store_true", help="Include state evidence detector")
    parser.add_argument("--relations", action="store_true", help="Include causal and modal detector")
    args = parser.parse_args()
    print(json.dumps(run(args.threshold, args.dataset, extended=args.extended, relations=args.relations), indent=2))
