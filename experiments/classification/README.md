# Document Classification Experiment

## Objective
Evaluate document-category classification using a TF-IDF and Logistic Regression pipeline.

## Dataset
- Total records: 92
- Languages represented: English only
- Categories: Expense Reimbursement, IT Access Request, Leave Request, Business Travel Request
- All records are synthetic and labelled.

This experiment does not establish multilingual classification performance.

## Experiment partitions
The baseline uses the first 80 records, split into 60 training and 20 test records using stratified sampling with random_state=42.

The expanded experiment retains the same 60 baseline training records and the same 20 test records, then adds 12 training records. The expanded partition contains 72 training records and 20 test records, with no train/test ID overlap.

## Model configuration
- TfidfVectorizer: ngram_range=(1, 2), sublinear_tf=True
- LogisticRegression: max_iter=1000, random_state=42

The model configuration is unchanged between experiments. The expanded experiment evaluates the effect of additional training records, not a new model architecture.

## Results
- Baseline: 60 training records, 20 test records, accuracy 0.95.
- Expanded: 72 training records, 20 test records, accuracy 1.00.
- The expanded experiment corrected the one baseline test prediction error without introducing regressions.
- Expanded test macro F1: 1.00.

## Reproduction
From the repository root, run:
`.\.venv\Scripts\python.exe experiments/classification/train_improved.py`

The script recreates the reproduced model, prediction CSV, and results JSON.

The reproduced model is byte-for-byte identical to the existing historical improved model artifact. Its duplicate binary is excluded from version control; the training script and supporting evidence are retained.

## Limitations
The test set contains only 20 synthetic English samples, with five samples per category. The reported 1.00 accuracy applies only to this small fixed test set. It is not evidence of general real-world or multilingual performance. A larger, independent, diverse multilingual dataset is required for stronger evaluation.
