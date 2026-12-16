import csv
import fasttext
from pathlib import Path

OUTPUT = Path("experiments/language_detection_robustness_results.csv")
MODEL_PATH = Path("models/lid.176.ftz")

# All non-Latin examples use Unicode escapes to avoid terminal encoding issues.
SAMPLES = [
    ("ROB001", "native_short", "hi", "\u0905\u0928\u0941\u0930\u094b\u0927"),
    ("ROB002", "native_short", "hi", "\u092a\u094d\u0930\u0924\u093f\u092a\u0942\u0930\u094d\u0924\u093f"),
    ("ROB003", "native_short", "te", "\u0c05\u0c2d\u0c4d\u0c2f\u0c30\u0c4d\u0c25\u0c28"),
    ("ROB004", "native_short", "te", "\u0c30\u0c40\u0c2f\u0c3f\u0c02\u0c2c\u0c30\u0c4d\u0c38\u0c4d\u200c\u0c2e\u0c46\u0c02\u0c1f\u0c4d"),
    ("ROB005", "transliteration", "hi", "Karmachari ne yatra kharch ki pratipurti ke liye aavedan jama kiya."),
    ("ROB006", "transliteration", "hi", "Vibhag prabandhak ne anurodh ki samiksha ki."),
    ("ROB007", "transliteration", "hi", "Mool raseed ko bhugtan ke pramaan ke roop mein joda gaya."),
    ("ROB008", "transliteration", "hi", "Karmachari ko vittiya application ka access chahiye."),
    ("ROB009", "transliteration", "te", "Udyogi prayana kharchula reimbursement kosam darakhastu samarpincharu."),
    ("ROB010", "transliteration", "te", "Vibhaga manager abhyarthananu parisheelincharu."),
    ("ROB011", "transliteration", "te", "Asalu receipt nu payment proof ga attach chesaru."),
    ("ROB012", "transliteration", "te", "Udyogiki financial application access avasaram."),
    ("ROB013", "mixed_script", "", "The employee \u0928\u0947 \u092f\u093e\u0924\u094d\u0930\u093e \u0916\u0930\u094d\u091a \u0915\u0940 reimbursement request submitted."),
    ("ROB014", "mixed_script", "", "Please review the \u0915\u0930\u094d\u092e\u091a\u093e\u0930\u0940 \u0915\u093e reimbursement request."),
    ("ROB015", "mixed_script", "", "The \u0935\u093f\u092d\u093e\u0917 manager approved the request."),
    ("ROB016", "mixed_script", "", "The employee \u0c09\u0c26\u0c4d\u0c2f\u0c4b\u0c17\u0c3f submitted the expense request."),
    ("ROB017", "mixed_script", "", "Please review the \u0c2a\u0c4d\u0c30\u0c2f\u0c3e\u0c23 \u0c16\u0c30\u0c4d\u0c1a\u0c41\u0c32 reimbursement request."),
    ("ROB018", "mixed_script", "", "The manager \u0c05\u0c2d\u0c4d\u0c2f\u0c30\u0c4d\u0c25\u0c28\u0c28\u0c41 approved yesterday."),
    ("ROB019", "numeric_business", "en", "Employee ID 1027543 submitted expense claim 45821 for INR 12500."),
    ("ROB020", "numeric_business", "en", "Request CR-2026-0198 requires approval before 2026-12-20."),
    ("ROB021", "numeric_business", "en", "Invoice INV-2026-0045 was submitted for EUR 250.75."),
]

def main():
    model = fasttext.load_model(str(MODEL_PATH))
    rows = []

    for sample_id, category, expected, text in SAMPLES:
        labels, scores = model.predict(text, k=3)
        predicted = labels[0].replace("__label__", "")

        rows.append({
            "sample_id": sample_id,
            "category": category,
            "expected_language": expected,
            "predicted_language": predicted,
            "model_score": f"{float(scores[0]):.6f}",
            "top_three": ";".join(
                f"{label.replace('__label__', '')}:{float(score):.6f}"
                for label, score in zip(labels, scores)
            ),
            "text": text,
        })

    with OUTPUT.open("w", encoding="utf-8-sig", newline="") as file:
        writer = csv.DictWriter(file, fieldnames=rows[0].keys())
        writer.writeheader()
        writer.writerows(rows)

    print("Robustness samples:", len(rows))
    print("Results saved:", OUTPUT)

if __name__ == "__main__":
    main()
