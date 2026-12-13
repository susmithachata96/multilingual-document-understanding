from pathlib import Path

import fasttext


PROJECT_ROOT = Path(__file__).resolve().parents[2]
MODEL_PATH = PROJECT_ROOT / "models" / "lid.176.ftz"

if not MODEL_PATH.exists():
    raise FileNotFoundError(
        f"Language identification model not found: {MODEL_PATH}"
    )

model = fasttext.load_model(str(MODEL_PATH))


def identify_language(text: str) -> dict:
    """Identify the dominant language in extracted document text."""

    cleaned_text = " ".join(text.split())

    if not cleaned_text:
        raise ValueError("Cannot identify the language of empty text.")

    labels, scores = model.predict(cleaned_text, k=1)

    language_code = labels[0].replace("__label__", "")

    return {
        "language_code": language_code,
        "model_score": float(scores[0]),
        "model": "fastText lid.176.ftz"
    }
