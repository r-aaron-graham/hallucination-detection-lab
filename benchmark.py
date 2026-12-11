"""Reproducible synthetic comparison; flagged is the positive class."""
import json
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

def run(threshold=0.5):
    methods = {
        "lexical": lambda a, s: evaluate_answer(" ".join(s.values()), a, threshold)[0],
        "source": lambda a, s: screen(a, s, threshold).flagged,
        "numeric": lambda a, s: screen_numbers(a, s, threshold).flagged,
        "entity": lambda a, s: screen_entities(a, s, threshold).flagged,
        "polarity": lambda a, s: screen_polarity(a, s, threshold).flagged,
    }
    results = {}
    for name, method in methods.items():
        rows = [{"id": i, "expected": e, "flagged": method(a, s)} for i,s,a,e in CASES]
        results[name] = {"metrics": metrics([(r["expected"], r["flagged"]) for r in rows]), "cases": rows}
    return {"dataset": "synthetic-development-v1", "threshold": threshold, "results": results}

if __name__ == "__main__":
    print(json.dumps(run(), indent=2))
