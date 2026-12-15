from pathlib import Path
import csv
import json
import hashlib

import joblib
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (
    accuracy_score,
    classification_report,
    confusion_matrix
)
from sklearn.pipeline import Pipeline

BASE = Path(__file__).resolve().parent

DATASET_FILE = BASE / "document_classification_dataset.csv"
TRAIN_FILE = BASE / "improved_train.csv"
TEST_FILE = BASE / "baseline_test.csv"

MODEL_FILE = BASE / "reproduced_improved_model.joblib"
PREDICTIONS_FILE = BASE / "reproduced_improved_predictions.csv"
RESULTS_FILE = BASE / "reproduced_improved_results.json"


def read_csv(path):
    with path.open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def sha256_ids(ids):
    content = "\n".join(ids).encode("utf-8")
    return hashlib.sha256(content).hexdigest()


# STEP 706: Load dataset and partitions
dataset = read_csv(DATASET_FILE)
train_rows = read_csv(TRAIN_FILE)
test_rows = read_csv(TEST_FILE)

print("Master dataset:", len(dataset))
print("Training records:", len(train_rows))
print("Testing records:", len(test_rows))


# STEP 707: Validate dataset identifiers
dataset_by_id = {row["sample_id"]: row for row in dataset}

assert len(dataset_by_id) == len(dataset), (
    "Duplicate sample IDs in master dataset."
)

train_ids = [row["sample_id"] for row in train_rows]
test_ids = [row["sample_id"] for row in test_rows]

assert len(train_ids) == len(set(train_ids)), (
    "Duplicate training IDs."
)
assert len(test_ids) == len(set(test_ids)), (
    "Duplicate test IDs."
)


# STEP 708: Validate partition sizes and separation
assert len(dataset) == 92
assert len(train_rows) == 72
assert len(test_rows) == 20
assert not (set(train_ids) & set(test_ids))
assert set(train_ids) | set(test_ids) == set(dataset_by_id)

print("Partition separation and coverage verified.")


# STEP 709: Validate partition records against master dataset
for row in train_rows + test_rows:
    original = dataset_by_id[row["sample_id"]]

    for field in ("text", "category", "language"):
        assert row[field] == original[field], (
            f"Partition mismatch: {row['sample_id']} / {field}"
        )

print("Partition contents match master dataset.")


# STEP 710: Prepare model inputs
X_train = [row["text"] for row in train_rows]
y_train = [row["category"] for row in train_rows]

X_test = [row["text"] for row in test_rows]
y_test = [row["category"] for row in test_rows]


# STEP 711: Define and train model
model = Pipeline([
    (
        "tfidf",
        TfidfVectorizer(
            ngram_range=(1, 2),
            sublinear_tf=True
        )
    ),
    (
        "classifier",
        LogisticRegression(
            max_iter=1000,
            random_state=42
        )
    )
])

model.fit(X_train, y_train)
predictions = model.predict(X_test)

print("Model training completed.")
print("Vocabulary size:", len(model.named_steps["tfidf"].vocabulary_))


# STEP 712: Evaluate model
accuracy = accuracy_score(y_test, predictions)

report = classification_report(
    y_test,
    predictions,
    output_dict=True,
    zero_division=0
)

matrix = confusion_matrix(
    y_test,
    predictions,
    labels=model.classes_
)

print("Accuracy:", accuracy)


# STEP 713: Save model and predictions
joblib.dump(model, MODEL_FILE)

with PREDICTIONS_FILE.open(
    "w", encoding="utf-8-sig", newline=""
) as f:
    writer = csv.DictWriter(
        f,
        fieldnames=[
            "sample_id",
            "actual_category",
            "predicted_category",
            "correct"
        ]
    )
    writer.writeheader()

    for row, actual, predicted in zip(
        test_rows, y_test, predictions
    ):
        writer.writerow({
            "sample_id": row["sample_id"],
            "actual_category": actual,
            "predicted_category": predicted,
            "correct": actual == predicted
        })


# STEP 714: Save experiment metadata
results = {
    "experiment": "Reproduced improved TF-IDF Logistic Regression",
    "dataset_samples": len(dataset),
    "training_samples": len(train_rows),
    "testing_samples": len(test_rows),
    "training_partition": TRAIN_FILE.name,
    "testing_partition": TEST_FILE.name,
    "test_set_origin": "Original baseline holdout",
    "model": {
        "vectorizer": "TfidfVectorizer",
        "ngram_range": [1, 2],
        "sublinear_tf": True,
        "classifier": "LogisticRegression",
        "max_iter": 1000,
        "random_state": 42
    },
    "accuracy": accuracy,
    "classification_report": report,
    "confusion_matrix": matrix.tolist(),
    "class_order": model.classes_.tolist(),
    "training_ids_sha256": sha256_ids(train_ids),
    "testing_ids_sha256": sha256_ids(test_ids)
}

with RESULTS_FILE.open("w", encoding="utf-8") as f:
    json.dump(results, f, indent=2)


# STEP 715: Reload artifacts and verify reproducibility
saved_model = joblib.load(MODEL_FILE)
saved_predictions = read_csv(PREDICTIONS_FILE)
saved_results = json.loads(
    RESULTS_FILE.read_text(encoding="utf-8")
)

reloaded_predictions = saved_model.predict(X_test).tolist()

saved_predictions_from_csv = [row['predicted_category'] for row in saved_predictions]

assert reloaded_predictions == predictions.tolist()
assert reloaded_predictions == saved_predictions_from_csv
assert len(saved_predictions) == 20
assert all(row["correct"] == "True" for row in saved_predictions)
assert saved_results["accuracy"] == accuracy

print("\n===== TRAINING SCRIPT VERIFICATION =====")
print("Saved model reload: PASS")
print("Saved prediction count:", len(saved_predictions))
print("All predictions correct:", True)
print("Saved report accuracy:", saved_results["accuracy"])
print("Training script completed successfully.")
