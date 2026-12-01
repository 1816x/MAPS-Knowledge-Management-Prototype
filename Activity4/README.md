# MAPS · Activity 4 — Evaluating the Activity 3 recommender

## Objective
Evaluate the unchanged TF-IDF / cosine Top-5 recommender on the same 38-document Aster Systems corpus. The fixed test uses seed `IR-01` and an information need about the command display freeze after network reconnect. The seed is excluded, so 37 documents are candidates.

## Contents

- `evaluate.py`: loads Activity 3's `Recommender` and corpus, generates the Top-5, compares all 37 candidates to `ground_truth.csv`, computes scikit-learn precision, recall, F1 and confusion matrix, and saves audit data and plots.
- `ground_truth.csv`: manually reviewed binary relevance judgments and reasons for all eligible documents.
- `build_infographic.py` and `assets/fonts/`: reproduce the organizational value infographic (Outfit, OFL license included).
- `make_console_evidence.py`: renders the saved, genuine `run.log` as an easy-to-review PNG. `build_report.py`: rebuilds the Word document from the generated results.
- `evidencias/`: console run log, rendered console evidence, all-document validation CSV, machine-readable metrics, confusion matrix, metric plot and infographic.
- `Informe_Actividad_4.docx`: illustrated summary and interpretation.

The companion `Activity3/corpus.csv` and `Activity3/recommender.py` in the delivery archive are unchanged inputs. No recommender training or ranking logic was altered for this activity.

## Dependencies and execution

Python 3.10+; install dependencies from the delivery archive root:

```bash
python -m pip install -r Activity4/requirements.txt
python Activity4/evaluate.py | tee Activity4/evidencias/run.log
python Activity4/build_infographic.py
python Activity4/make_console_evidence.py
python Activity4/build_report.py
```

The first command prints the seed, ordered IDs and cosine scores, confusion matrix, and metrics. It overwrites the generated CSV/JSON/charts in `Activity4/evidencias/`. The infographic command regenerates its PNG.

## Test specification

- Need: investigate and remedy the command display freeze after network reconnect.
- Relevant: documents that directly support incident triage, reproduction, recovery or correction for this failure: `PP-01`, `TP-01`, `TG-01`, `RN-01`.
- Retrieved: membership in the five recommendations returned for `IR-01` (not whether an individual score is positive).
- Unit: the 37 eligible documents. Positive class means relevant or retrieved; `IR-01` is not scored.

| Top-5 rank | Document | Cosine | Judged relevant? |
|---:|---|---:|---|
| 1 | PP-01 | 0.1999 | Yes |
| 2 | IR-04 | 0.1665 | No |
| 3 | TP-01 | 0.1279 | Yes |
| 4 | RN-01 | 0.1206 | Yes |
| 5 | IR-06 | 0.1030 | No |

TP=3, FP=2, FN=1, TN=31; precision=0.6000, recall=0.7500, F1=0.6667. `TG-01` is the missed relevant runbook. The full row-level comparison, including 31 true negatives, is in `evidencias/validation.csv`.

## Interpretation and limits

Recall exceeds precision in this one scenario. The tool finds three of the four judged useful documents, but two of five recommendations are unrelated. A false positive can waste a support engineer's time; missing the recovery guide may delay the correct procedure. This small simulated corpus and one hand-reviewed information need are an illustrative diagnostic, not a population performance estimate. Re-evaluate with more queries and independent expert labels before changing a production search system.
