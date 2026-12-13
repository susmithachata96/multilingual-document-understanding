from pathlib import Path

import joblib

PROJECT_ROOT = Path(__file__).resolve().parents[2]
MODEL_PATH = (
    PROJECT_ROOT
    / "experiments"
    / "classification"
    / "improved_tfidf_logistic_baseline.joblib"
)

if not MODEL_PATH.exists():
    raise FileNotFoundError(
        f"Document classification model not found: {MODEL_PATH}"
    )

model = joblib.load(MODEL_PATH)

ALLOWED_CATEGORIES = {
    "Expense Reimbursement",
    "IT Access Request",
    "Leave Request",
    "Business Travel Request",
}

HEADING_PATTERNS = {
    "Expense Reimbursement": [
        "EXPENSE REIMBURSEMENT REQUEST",
    ],
    "IT Access Request": [
        "IT ACCESS REQUEST",
        "ACCESS REQUEST",
    ],
    "Leave Request": [
        "LEAVE REQUEST",
        "LEAVE APPLICATION",
    ],
    "Business Travel Request": [
        "BUSINESS TRAVEL REQUEST",
        "TRAVEL REQUEST",
    ],
}


def classify_document(text: str) -> dict:
    cleaned_text = " ".join(text.split())

    if not cleaned_text:
        raise ValueError("Document text cannot be empty.")

    lines = [
        line.strip().upper()
        for line in text.splitlines()
        if line.strip()
    ]

    # Check only the opening five non-empty lines for a document heading.
    heading_lines = lines[:5]

    for category, patterns in HEADING_PATTERNS.items():
        for line in heading_lines:
            for pattern in patterns:
                if pattern in line:
                    return {
                        "category": category,
                        "method": "document_heading",
                        "evidence": line,
                        "model": None,
                    }

    # Fall back to the trained ML classifier.
    prediction = model.predict([cleaned_text])[0]

    if prediction not in ALLOWED_CATEGORIES:
        raise ValueError(f"Unexpected document category: {prediction}")

    return {
        "category": prediction,
        "method": "tfidf_logistic_regression",
        "evidence": "No recognised document heading found.",
        "model": "TF-IDF + Logistic Regression",
    }
