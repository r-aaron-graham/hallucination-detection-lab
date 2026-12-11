# Hallucination Detection Lab

**Cognitive Infrastructure Labs | Evidence-grounded AI evaluation engineering**

A dependency-light research prototype comparing seven screening methods for cited AI responses. It preserves the original lexical baseline and adds source-ID, numerical, entity–quantity constrained polarity, temporal state evidence and explicit causal/modal checks.

## Reviewer quick start

- [Interactive dashboard source](docs/dashboard.html) — download the HTML and open it locally in a browser; GitHub's file viewer does not execute it.
- [Measured benchmark evidence](reports/benchmark-results.json) — case-level outcomes and provenance.
- [Seven-method challenge evidence](reports/challenge-relations-results.json) — measured results and case-level classifications.
- [Latest verified seven-method CI](https://github.com/r-aaron-graham/hallucination-detection-lab/actions/runs/48862453233) — 66 tests passed at commit `c24f2a6`.
- [Original verified CI execution](https://github.com/r-aaron-graham/hallucination-detection-lab/actions/runs/48856077002) — 40 tests passed at commit `fb03216`.

```bash
python -m pip install -c requirements.lock -r requirements-dev.txt
python -m pytest -q
python benchmark.py
python benchmark.py --extended --relations --dataset datasets/challenge-v1.json
```

## Measured development benchmark

| Detector | Precision | Recall | F1 | False positives | False negatives |
|---|---:|---:|---:|---:|---:|
| Lexical | 50.00% | 16.67% | 25.00% | 1 | 5 |
| Source-aware | 66.67% | 33.33% | 44.44% | 1 | 4 |
| Numerical | 75.00% | 50.00% | 60.00% | 1 | 3 |
| Entity-aware | 80.00% | 66.67% | 72.73% | 1 | 2 |
| Polarity | 85.71% | 100.00% | 92.31% | 1 | 0 |

These are measured results from **10 synthetic development fixtures**, six requiring flags and four requiring passes, at a shared threshold of 0.5. The final F1 improvement is 67.31 percentage points. All stages incorrectly flag a faithful paraphrase (25% false-positive rate). This is not an independent benchmark, general hallucination accuracy, or a production-readiness claim.

## Measured challenge benchmark

| Detector | Recall | F1 | False positives | False negatives |
|---|---:|---:|---:|---:|
| Lexical | 0% | 0% | 0 | 5 |
| Source-aware | 0% | 0% | 0 | 5 |
| Numerical | 0% | 0% | 0 | 5 |
| Entity-aware | 20% | 33.33% | 0 | 4 |
| Polarity | 20% | 33.33% | 0 | 4 |
| State evidence | 60% | 75% | 0 | 2 |
| Relations | 100% | 100% | 0 | 0 |

Eight author-created challenge fixtures (five unsupported, three valid), threshold 0.5. The final detector matches all eight labels after targeted development on these cases; this is **not held-out accuracy**. Earlier failure evidence is retained in [initial challenge results](reports/challenge-results.json) and [six-method results](reports/challenge-extended-results.json).

## Architecture

```mermaid
flowchart TD
    A[Candidate answer and source mapping] --> B[Lexical baseline]
    A --> C[Source-aware screening]
    C --> D[Literal number checks]
    D --> E[Entity relation quantity unit checks]
    E --> F[Constrained polarity checks]
    B --> G[Comparative benchmark]
    C --> G
    D --> G
    E --> G
    F --> J[Entity state and tense evidence]
    J --> K[Explicit causal and modal matching]
    F --> G
    J --> G
    K --> G
    G --> H[Case outcomes and confusion matrices]
    H --> I[JSON evidence and dashboard]
```

| Module | Responsibility | Boundary |
|---|---|---|
| [detector.py](detector.py) | Lexical overlap and citation syntax | No factual verification |
| [source_screen.py](source_screen.py) | Source IDs and cited evidence | No source authentication |
| [numeric_screen.py](numeric_screen.py) | Literal numerical consistency | No unit conversion |
| [entity_screen.py](entity_screen.py) | Narrow entity–quantity grammar | No general relation extraction |
| [polarity_screen.py](polarity_screen.py) | Explicit negation and opposing states | No general semantic entailment |
| [state_evidence_screen.py](state_evidence_screen.py) | Match recognized state and tense against cited evidence | Narrow grammar; no temporal reasoning |
| [relation_screen.py](relation_screen.py) | Match explicit causal and modal sentences | May reject paraphrases; misses implicit causality |
| [benchmark.py](benchmark.py) | Comparative metrics | Development fixtures only |

## Original baseline documentation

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

These categories describe baseline limitations; measured development results are reported above. Treat the detector as a low-cost screening baseline, not a factual verifier. A stronger evaluation would use claim-level entailment, source-ID validation and a separately labeled test set.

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

The tests exercise overlap, citation markers, threshold decisions, numerical and state checks, causal and modal claims, dataset validation and dashboard evidence consistency. The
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
