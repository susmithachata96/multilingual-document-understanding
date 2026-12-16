# Error Attribution and Pipeline Evaluation

## Purpose

These experiments examine how extraction discrepancies, validation
findings, and review requirements are represented in the synthetic
expense-document pipeline. They do not establish user fault or intent.

## Experiment groups

### Controlled attribution experiments

- `evaluate_error_attribution.py`: initial controlled scenarios.
- `evaluate_error_attribution_expanded.py`: expanded controlled scenarios.
- `ground_truth.csv` and `predictions.csv`: initial scenario inputs.
- `expanded_ground_truth.csv` and
  `expanded_controlled_predictions.csv`: expanded scenario inputs.
- Corresponding evaluation outputs are stored in the CSV result files.

### Pipeline experiments

- `evaluate_pipeline_attribution.py`: evaluates synthetic cases through
  the extraction and validation pipeline, including a controlled
  extraction mutation.
- `evaluate_pipeline_metrics.py`: evaluates independent expected-value,
  extraction-status, and validation-code matches.
- `pipeline_ground_truth.csv`: expected pipeline outcomes.
- `pipeline_evaluation_results.csv`: pipeline attribution results.
- `independent_pipeline_metrics.csv`: independent metric results.

## Independent pipeline metrics

- Evaluated records: 7
- Value matches: 6/7
- Extraction-status matches: 7/7
- Validation matches: 7/7

Detection-status distribution:

- `no_discrepancy_detected`: 1
- `requires_manual_review`: 1
- `reviewed_without_blame`: 5

## Interpretation and limitations

These are small, synthetic, controlled evaluations. Their results
measure agreement with the constructed scenarios and expected labels.
They are not estimates of real-world error-attribution accuracy.

A detected discrepancy does not prove who caused it. Malformed or
missing source information can remain undetermined and require review.
Validation findings describe rule violations or inconsistencies, not
intent or responsibility.

The independent metrics file records value, status, validation, and
detection-status fields. It does not independently establish factual
truth beyond its synthetic expected values.

## Reproduction

Run from the repository root in PowerShell:

```powershell
$env:PYTHONPATH = (Get-Location).Path

.\.venv\Scripts\python.exe experiments/error_attribution/evaluate_pipeline_attribution.py
.\.venv\Scripts\python.exe experiments/error_attribution/evaluate_pipeline_metrics.py
```
