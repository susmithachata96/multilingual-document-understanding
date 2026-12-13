import csv
import fasttext
from pathlib import Path
from collections import Counter, defaultdict

MODEL_PATH = Path("models/lid.176.ftz")
DATASET_PATH = Path("experiments/language_detection_benchmark.csv")
PREDICTIONS_PATH = Path("experiments/language_detection_predictions.csv")

def main():
    if not MODEL_PATH.exists():
        raise FileNotFoundError(f"Model not found: {MODEL_PATH}")

    if not DATASET_PATH.exists():
        raise FileNotFoundError(f"Dataset not found: {DATASET_PATH}")

    model = fasttext.load_model(str(MODEL_PATH))

    with DATASET_PATH.open("r", encoding="utf-8-sig", newline="") as file:
        samples = list(csv.DictReader(file))

    if not samples:
        raise ValueError("The benchmark dataset is empty.")

    correct = 0
    language_results = defaultdict(lambda: {"correct": 0, "total": 0})
    confusion = Counter()
    prediction_rows = []

    for sample in samples:
        expected = sample["language_code"].strip()
        text = sample["text"].strip()

        labels, probabilities = model.predict(text, k=3)
        predicted = labels[0].replace("__label__", "")
        confidence = float(probabilities[0])

        passed = predicted == expected
        correct += int(passed)

        language = sample["language"]
        language_results[language]["total"] += 1
        language_results[language]["correct"] += int(passed)
        confusion[(expected, predicted)] += 1

        prediction_rows.append({
            "sample_id": sample["sample_id"],
            "language": language,
            "expected": expected,
            "predicted": predicted,
            "confidence": f"{confidence:.6f}",
            "result": "PASS" if passed else "FAIL",
            "text_type": sample["text_type"]
        })

    total = len(samples)
    accuracy = correct / total * 100

    print("\nFASTTEXT MULTILINGUAL LANGUAGE IDENTIFICATION")
    print("=" * 60)
    print(f"Total samples: {total}")
    print(f"Correct predictions: {correct}")
    print(f"Incorrect predictions: {total - correct}")
    print(f"Overall accuracy: {accuracy:.2f}%")

    print("\nPER-LANGUAGE PERFORMANCE")
    print("-" * 60)

    for language in sorted(language_results):
        result = language_results[language]
        language_accuracy = (
            result["correct"] / result["total"] * 100
        )
        print(
            f"{language:12} "
            f"{result['correct']}/{result['total']} "
            f"({language_accuracy:.2f}%)"
        )

    print("\nCONFUSION MATRIX")
    print("Rows = expected language; columns = predicted language")

    language_codes = sorted({
        sample["language_code"] for sample in samples
    })

    print("Expected\\Predicted | " + " | ".join(language_codes))

    for expected in language_codes:
        values = [
            str(confusion[(expected, predicted)])
            for predicted in language_codes
        ]
        print(f"{expected:18} | " + " | ".join(values))

    with PREDICTIONS_PATH.open(
        "w", encoding="utf-8-sig", newline=""
    ) as file:
        fieldnames = [
            "sample_id", "language", "expected",
            "predicted", "confidence", "result", "text_type"
        ]
        writer = csv.DictWriter(file, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(prediction_rows)

    print(f"\nPredictions saved to: {PREDICTIONS_PATH}")
    print("\nEvaluation completed.")

if __name__ == "__main__":
    main()
