# Backend — Translation & Evaluation Pipeline

This module handles translation of English IndicNews articles into five regional Indian
languages and evaluates quality using three reference-free metrics.

---


---

## Translation

Translates 500 samples per language from the L3Cube-IndicNews English corpus.

```bash
# Translate all languages (default: SHC, 500 samples, 10 workers)
uv run python run_translate.py

# Choose dataset split
uv run python run_translate.py --dataset SHC    # Short Headlines
uv run python run_translate.py --dataset LPC    # Long Paragraphs
uv run python run_translate.py --dataset LDC    # Full Documents

# Target specific languages
uv run python run_translate.py --dataset SHC --langs Telugu Bengali Tamil

# Custom sample count and concurrency
uv run python run_translate.py --dataset LPC --samples 200 --workers 5
```

### Output
Each run produces:
outputs/translations/{Language}_{DATASET}_translations.json
outputs/translations/all_{DATASET}_translations.json

## Evaluation

Runs three validators on all translated outputs for a given dataset split.

```bash
# Evaluate all languages
uv run python run_eval.py --dataset SHC

# Evaluate specific languages
uv run python run_eval.py --dataset LPC --langs Telugu Bengali
```
## Validators

| Validator | Method | Threshold |
|---|---|---|
| **Val1** — Category Consistency | `facebook/bart-large-mnli` zero-shot | Category must match source |
| **Val2** — Length Ratio | `len(translation) / len(source)` | $r \in [0.5,\ 3.0]$ |
| **Val3** — COMET Quality | `Unbabel/wmt22-cometkiwi-da` | Score $\geq 0.75$ |

### Output
outputs/eval/{Language}_{DATASET}_eval.json
outputs/eval/eval_full.csv
outputs/eval/eval_summary.csv
