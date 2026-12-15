import csv
from decimal import Decimal, InvalidOperation
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent

GROUND_TRUTH = BASE_DIR / "pipeline_ground_truth.csv"
PIPELINE_RESULTS = BASE_DIR / "pipeline_evaluation_results.csv"
OUTPUT = BASE_DIR / "independent_pipeline_metrics.csv"


def values_match(expected, actual):
    expected = (expected or "").strip()
    actual = (actual or "").strip()

    if not expected and not actual:
        return True

    try:
        return Decimal(expected) == Decimal(actual)
    except InvalidOperation:
        return expected.casefold() == actual.casefold()


with GROUND_TRUTH.open(encoding="utf-8-sig", newline="") as file:
    annotations = {
        row["sample_id"]: row
        for row in csv.DictReader(file)
    }

with PIPELINE_RESULTS.open(encoding="utf-8-sig", newline="") as file:
    predictions = {
        row["sample_id"]: row
        for row in csv.DictReader(file)
    }

if not annotations or set(annotations) != set(predictions):
    raise ValueError(
        "Ground-truth and pipeline sample IDs must match and be non-empty."
    )

results = []

for sample_id, expected in annotations.items():
    actual = predictions[sample_id]

    value_ok = values_match(
        expected["expected_value"],
        actual["actual_value"]
    )

    status_ok = (
        expected["expected_status"]
        == actual["extraction_status"]
    )

    expected_codes = sorted(
        code for code in expected["expected_validation_codes"].split("|")
        if code
    )
    actual_codes = sorted(
        code for code in actual["validation_codes"].split("|")
        if code
    )

    validation_ok = expected_codes == actual_codes
    findings_exist = bool(actual_codes)
    app_attribution = actual["application_attribution"]
    evidence_status = actual.get("evidence_verification_status", "not_available")

    # An evidence mismatch means the application detected an
    # inconsistency between preserved source evidence and extraction.
    if evidence_status == "mismatch":
        detection_status = "requires_manual_review"
    elif not value_ok:
        detection_status = (
            "missed_extraction_discrepancy"
            if app_attribution == "no_finding"
            else "requires_manual_review"
        )
    elif findings_exist and app_attribution == "undetermined":
        detection_status = "reviewed_without_blame"
    elif not findings_exist and app_attribution == "no_finding":
        detection_status = "no_discrepancy_detected"
    else:
        detection_status = "unexpected_application_outcome"

    results.append({
        "sample_id": sample_id,
        "field": expected["field"],
        "value_match": "yes" if value_ok else "no",
        "status_match": "yes" if status_ok else "no",
        "validation_match": "yes" if validation_ok else "no",
        "detection_status": detection_status,
    })

with OUTPUT.open("w", encoding="utf-8", newline="") as file:
    writer = csv.DictWriter(file, fieldnames=results[0].keys())
    writer.writeheader()
    writer.writerows(results)

total = len(results)

for metric in ("value_match", "status_match", "validation_match"):
    passed = sum(row[metric] == "yes" for row in results)
    print(f"{metric}: {passed}/{total}")

print("\nApplication outcome distribution:")
from collections import Counter
for outcome, count in sorted(
    Counter(row["detection_status"] for row in results).items()
):
    print(f"{outcome}: {count}")

print(f"\nResults saved to: {OUTPUT}")
