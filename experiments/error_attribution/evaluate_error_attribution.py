import csv
from decimal import Decimal
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent

def read_csv(filename):
    with (BASE_DIR / filename).open(
        "r", encoding="utf-8-sig", newline=""
    ) as file:
        return {
            row["sample_id"]: row
            for row in csv.DictReader(file)
        }

ground_truth = read_csv("ground_truth.csv")
predictions = read_csv("controlled_predictions.csv")

results = []

for sample_id, reference in ground_truth.items():
    prediction = predictions.get(sample_id)

    if prediction is None:
        raise ValueError(f"Missing prediction for {sample_id}")

    expected = reference["expected_value"].strip()
    actual = prediction["actual_extracted_value"].strip()

    if not expected and not actual:
        value_match = "not_comparable"
        observed_attribution = "undetermined"
    elif expected and actual:
        value_match = (
            "match"
            if Decimal(expected) == Decimal(actual)
            else "mismatch"
        )
        observed_attribution = (
            "none" if value_match == "match"
            else "extraction_error"
        )
    else:
        value_match = "mismatch"
        observed_attribution = "undetermined"

    results.append({
        "sample_id": sample_id,
        "expected_attribution": reference["expected_attribution"],
        "observed_attribution": observed_attribution,
        "value_match": value_match,
        "attribution_match": (
            "yes"
            if observed_attribution == reference["expected_attribution"]
            else "no"
        ),
    })

output_path = BASE_DIR / "evaluation_results.csv"

with output_path.open(
    "w", encoding="utf-8", newline=""
) as file:
    writer = csv.DictWriter(file, fieldnames=results[0].keys())
    writer.writeheader()
    writer.writerows(results)

for result in results:
    print(result)

print(f"\nEvaluation saved to: {output_path}")
