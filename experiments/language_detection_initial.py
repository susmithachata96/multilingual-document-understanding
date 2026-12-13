import fasttext
from pathlib import Path

MODEL_PATH = Path("models/lid.176.ftz")

SAMPLES = {
    "English": {
        "expected": "en",
        "text": "The employee submitted an expense reimbursement request."
    },
    "Hindi": {
        "expected": "hi",
        "text": "कर्मचारी ने व्यय प्रतिपूर्ति के लिए अनुरोध जमा किया।"
    },
    "Telugu": {
        "expected": "te",
        "text": "ఉద్యోగి ఖర్చుల రీయింబర్స్‌మెంట్ కోసం అభ్యర్థనను సమర్పించారు."
    },
    "Spanish": {
        "expected": "es",
        "text": "El empleado presentó una solicitud de reembolso de gastos."
    },
    "French": {
        "expected": "fr",
        "text": "L'employé a soumis une demande de remboursement de frais."
    },
    "Greek": {
        "expected": "el",
        "text": "Ο υπάλληλος υπέβαλε αίτημα επιστροφής εξόδων."
    }
}


def main():
    if not MODEL_PATH.exists():
        raise FileNotFoundError(f"Model not found: {MODEL_PATH}")

    model = fasttext.load_model(str(MODEL_PATH))

    correct = 0
    total = len(SAMPLES)

    print("INITIAL SIX-LANGUAGE IDENTIFICATION EXPERIMENT")
    print("-" * 55)

    for language, sample in SAMPLES.items():
        labels, probabilities = model.predict(sample["text"], k=3)
        predicted = labels[0].replace("__label__", "")
        confidence = float(probabilities[0])

        passed = predicted == sample["expected"]
        correct += int(passed)

        print(f"\nLanguage: {language}")
        print(f"Expected: {sample['expected']}")
        print(f"Predicted: {predicted}")
        print(f"Confidence: {confidence:.4f}")
        print(f"Result: {'PASS' if passed else 'FAIL'}")

        print("Top three predictions:")
        for label, probability in zip(labels, probabilities):
            print(
                f"  {label.replace('__label__', '')}: "
                f"{float(probability):.4f}"
            )

    print("\n" + "-" * 55)
    print(f"Correct predictions: {correct}/{total}")
    print(f"Observed accuracy: {correct / total * 100:.2f}%")
    print("Note: This is a preliminary six-sample experiment,")
    print("not a representative language-identification benchmark.")


if __name__ == "__main__":
    main()
