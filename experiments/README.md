# Language Identification Experiments

## Purpose

These experiments evaluate the locally deployed fastText language
identification model used by the document-processing prototype.

## Model

- Model file: `models/lid.176.ftz`
- Library: fastText
- Prediction output: language label and raw model score
- The application reports the raw score as `model_score`.
- The raw score is not calibrated confidence and is not converted
  into a percentage or clamped to a fixed range.

## Preliminary six-language experiment

Run:

    .\.venv\Scripts\python.exe experiments/language_detection_initial.py

This experiment uses one manually selected text sample for each of
six languages: English, Hindi, Telugu, Spanish, French, and Greek.

It is an initial functional check, not a representative benchmark.
The saved output is `language_detection_initial_results.txt`.

## 60-sample benchmark

Run:

    .\.venv\Scripts\python.exe experiments/evaluate_language_benchmark.py

Dataset: `language_detection_benchmark.csv`

Generated predictions: `language_detection_predictions.csv`

The benchmark contains 60 samples across six languages. Results must
be interpreted in light of dataset size, sample construction, and
text-type coverage. They do not establish performance on all documents,
dialects, mixed-language text, or noisy extracted text.

## Interpretation

- `predicted` is the model's top-ranked language label.
- `model_score` is the raw score returned by fastText.
- `PASS` means the prediction matches the expected label for that sample.
- Accuracy is measured against the experiment dataset and is not a
  guarantee of production accuracy.
