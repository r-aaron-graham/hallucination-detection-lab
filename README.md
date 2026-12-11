# Hallucination detection lab

A lexical baseline for response evaluation. `detector.py` measures the fraction
of answer tokens appearing in a source context and checks for a bracketed
citation marker. It flags answers below a configurable overlap threshold or
without a marker.

## Evaluation pipeline and failure modes

```mermaid
flowchart TD
    A[Source context] --> C[Lexical overlap]
    B[Candidate answer] --> C
    B --> D[Citation marker check]
    C --> E{Threshold and marker pass?}
    D --> E
    E -->|Yes| F[Not flagged by heuristic]
    E -->|No| G[Flag for inspection]
```

| Challenge case | Why the baseline is limited |
| --- | --- |
| Negation | Shared vocabulary can conceal contradictory meaning |
| Fabricated citation | Marker syntax does not establish source validity |
| Faithful paraphrase | Low overlap can penalize a correct answer |
| Wrong numerical claim | Most surrounding words can still match |

These are proposed adversarial evaluation categories, not measured results. Treat the detector as a low-cost screening baseline, not a factual verifier. A stronger evaluation would use claim-level entailment, source-ID validation and a separately labeled test set.

## Run the example

From the repository root:

```bash
python -c "from detector import evaluate_answer; print(evaluate_answer('Solar panels convert sunlight into electricity.', 'Solar panels convert sunlight into electricity [1].', 0.3))"
```

The flag is `False` and the overlap score is about `0.8571` for this fixture.
The marker contributes a token absent from the context. Word variations,
negation, and factual correctness need further evaluation. A citation marker
does not verify that the cited source exists or supports a claim.

## Source-aware screening

The original detector remains available for baseline comparisons. The new
`source_screen.py` module checks citation IDs against a caller-supplied source
mapping and calculates lexical overlap using only cited evidence.

```python
from source_screen import screen

sources = {"1": "Water freezes."}
print(screen("Water freezes [1].", sources))
print(screen("Water freezes [999].", sources))
```

The first example is expected to pass the screen; the second is expected to
be flagged with an unknown-source reason. Citation IDs are case-sensitive.
This module does not authenticate source provenance or verify entailment,
negation, or numerical claims.

Run the new regression cases with:

```bash
python -m pytest -q tests/test_source_screen.py tests/test_adversarial.py
```

## Verify

```bash
python -m pip install -r requirements.txt
python -m pytest -q
```

The tests exercise overlap, citation markers, and threshold decisions. The
word-variation example has exactly 0.5 lexical overlap.

## Deployment verification

Use Python 3.12 on Linux. CI and Docker apply the checked-in dependency constraints.

```sh
python -m pip install -c requirements.lock -r requirements-dev.txt
python -m pytest -q
docker build -t reviewer-smoke .
docker run --rm reviewer-smoke
```

Expected result: an unflagged answer and a lexical overlap around `0.8571`. This is a heuristic over a fixture; the result alone cannot establish factual correctness.
