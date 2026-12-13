import csv
import json
from pathlib import Path

import joblib
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (
    accuracy_score,
    classification_report,
    confusion_matrix
)
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline

BASE = Path("experiments/classification")
DATASET = BASE / "document_classification_dataset.csv"

with DATASET.open(encoding="utf-8-sig", newline="") as f:
    rows = list(csv.DictReader(f))

texts = [row["text"] for row in rows]
labels = [row["category"] for row in rows]

X_train, X_test, y_train, y_test, train_rows, test_rows = train_test_split(
    texts,
    labels,
    rows,
    test_size=0.25,
    random_state=42,
    stratify=labels
)

model = Pipeline([
    ("tfidf", TfidfVectorizer(ngram_range=(1, 2), sublinear_tf=True)),
    ("classifier", LogisticRegression(max_iter=1000, random_state=42))
])

model.fit(X_train, y_train)
predictions = model.predict(X_test)

joblib.dump(model, BASE / "tfidf_logistic_baseline.joblib")

with (BASE / "classification_predictions.csv").open(
    "w", encoding="utf-8-sig", newline=""
) as f:
    writer = csv.DictWriter(
        f,
        fieldnames=["sample_id", "actual_category", "predicted_category", "correct"]
    )
    writer.writeheader()

    for row, actual, predicted in zip(test_rows, y_test, predictions):
        writer.writerow({
            "sample_id": row["sample_id"],
            "actual_category": actual,
            "predicted_category": predicted,
            "correct": actual == predicted
        })

report = classification_report(
    y_test, predictions, output_dict=True, zero_division=0
)

results = {
    "experiment": "TF-IDF and Logistic Regression baseline",
    "dataset_samples": len(rows),
    "training_samples": len(X_train),
    "testing_samples": len(X_test),
    "random_state": 42,
    "accuracy": accuracy_score(y_test, predictions),
    "classification_report": report,
    "confusion_matrix": confusion_matrix(
        y_test, predictions, labels=model.classes_
    ).tolist(),
    "class_order": model.classes_.tolist()
}

with (BASE / "classification_results.json").open(
    "w", encoding="utf-8"
) as f:
    json.dump(results, f, indent=2)

print("Model saved.")
print("Predictions saved.")
print("Evaluation results saved.")
print("Accuracy:", round(results["accuracy"], 4))

