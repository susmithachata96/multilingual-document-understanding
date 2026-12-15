import csv
from decimal import Decimal, InvalidOperation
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

def values_match(expected, actual):
    expected = expected.strip()
    actual = actual.strip()

    if not expected or not actual:
        return "not_comparable"

    try:
        return (
            "match"
            if Decimal(expected) == Decimal(actual)
            else "mismatch"
        )
    except InvalidOperation:
        return (
            "match"
            if expected.casefold() == actual.casefold()
            else "mismatch"
        )

ground_truth = read_csv("expanded_ground_truth.csv")
predictions = read_csv("expanded_controlled_predictions.csv")

if set(ground_truth) != set(predictions):
    raise ValueError(
        "Ground-truth and prediction sample IDs do not match."
    )

results = []

for sample_id, reference in ground_truth.items():
    prediction = predictions[sample_id]

    expected = reference["expected_value"].strip()
    actual = prediction["actual_extracted_value"].strip()
    status = prediction["extraction_status"].strip()
    validation_code = reference["validation_code"].strip()
    expected_attribution = reference["expected_attribution"].strip()
    reference_basis = reference["reference_basis"].strip()

    value_match = values_match(expected, actual)

    # Attribute extraction errors only when independent source
    # annotation establishes the expected value.
    if (
        reference_basis == "independent_source_annotation"
        and expected
        and actual
        and value_match == "mismatch"
    ):
        observed_attribution = "extraction_error"

    # A correctly extracted value can still violate a business rule.
    elif (
        reference_basis == "independent_source_annotation"
        and expected
        and actual
        and value_match == "match"
        and validation_code
    ):
        observed_attribution = "validation_issue"

    elif (
        reference_basis == "independent_source_annotation"
        and expected
        and actual
        and value_match == "match"
        and not validation_code
    ):
        observed_attribution = "none"

    # Missing or malformed source evidence is not enough to
    # establish the origin of the problem.
    else:
        observed_attribution = "undetermined"

    results.append({
        "sample_id": sample_id,
        "field_name": reference["field_name"],
        "scenario_type": reference["scenario_type"],
        "extraction_status": status,
        "validation_code": validation_code,
        "value_match": value_match,
        "expected_attribution": expected_attribution,
        "observed_attribution": observed_attribution,
        "attribution_match": (
            "yes"
            if observed_attribution == expected_attribution
            else "no"
        ),
    })

output_path = BASE_DIR / "expanded_evaluation_results.csv"

with output_path.open(
    "w", encoding="utf-8", newline=""
) as file:
    writer = csv.DictWriter(
        file,
        fieldnames=results[0].keys()
    )
    writer.writeheader()
    writer.writerows(results)

for result in results:
    print(result)

matched = sum(
    result["attribution_match"] == "yes"
    for result in results
)

print(f"\nAttribution agreement: {matched}/{len(results)}")
print(f"Evaluation saved to: {output_path}")
