import csv
from datetime import date
from pathlib import Path

from backend.app.expense_extractor import extract_expense_fields
from backend.app.expense_validator import validate_expense
from backend.app.evidence_verifier import verify_amount_evidence

BASE_DIR = Path(__file__).resolve().parent
REFERENCE_DATE = date(2026, 12, 13)

VALID_DOCUMENT = """EXPENSE REIMBURSEMENT REQUEST
Employee ID: EMP1001
Employee Name: Alex Morgan
Department: Technology
Expense Date: 10 December 2026
Expense Category: Business Travel
Description: Client meeting travel
Amount: INR 2500
Currency: INR
Payment Method: Personal Card
"""

SCENARIOS = [
    {
        "sample_id": "PIPE001",
        "scenario": "correct_extraction",
        "document": VALID_DOCUMENT,
        "field": "amount",
        "expected_value": 2500.0,
        "expected_attribution": "none",
        "controlled_error": False,
    },
    {
        "sample_id": "PIPE002",
        "scenario": "controlled_extraction_error",
        "document": VALID_DOCUMENT.replace(
            "Amount: INR 2500", "Amount: INR 1500"
        ),
        "field": "amount",
        "expected_value": 1500.0,
        "expected_attribution": "extraction_error",
        "controlled_error": True,
    },
    {
        "sample_id": "PIPE003",
        "scenario": "malformed_source",
        "document": VALID_DOCUMENT.replace(
            "Amount: INR 2500", "Amount: INR ABC"
        ),
        "field": "amount",
        "expected_value": None,
        "expected_attribution": "undetermined",
        "controlled_error": False,
    },
    {
        "sample_id": "PIPE004",
        "scenario": "missing_employee_id",
        "document": VALID_DOCUMENT.replace(
            "Employee ID: EMP1001\n", ""
        ),
        "field": "employee_id",
        "expected_value": None,
        "expected_attribution": "undetermined",
        "controlled_error": False,
    },
    {
        "sample_id": "PIPE005",
        "scenario": "zero_amount",
        "document": VALID_DOCUMENT.replace(
            "Amount: INR 2500", "Amount: INR 0"
        ),
        "field": "amount",
        "expected_value": 0.0,
        "expected_attribution": "validation_issue",
        "controlled_error": False,
    },
    {
        "sample_id": "PIPE006",
        "scenario": "currency_mismatch",
        "document": VALID_DOCUMENT.replace(
            "Currency: INR", "Currency: USD"
        ),
        "field": "currency",
        "expected_value": "USD",
        "expected_attribution": "validation_issue",
        "controlled_error": False,
    },
    {
        "sample_id": "PIPE007",
        "scenario": "future_expense_date",
        "document": VALID_DOCUMENT.replace(
            "10 December 2026", "20 December 2026"
        ),
        "field": "expense_date",
        "expected_value": "20 December 2026",
        "expected_attribution": "validation_issue",
        "controlled_error": False,
    },
]

results = []

for scenario in SCENARIOS:
    extraction = extract_expense_fields(scenario["document"])
    fields = extraction["fields"]
    field_name = scenario["field"]
    field = fields[field_name]

    # Simulate an extraction defect only for PIPE002.
    if scenario["controlled_error"]:
        fields["amount"]["extracted_value"]["amount"] = 150.0

    validation = validate_expense(
        extraction,
        reference_date=REFERENCE_DATE,
    )

    # Verify amount evidence after any controlled extraction mutation.
    # This checks internal source/extraction consistency, not factual truth.
    if field_name == "amount":
        evidence_verification = verify_amount_evidence(field)
    else:
        evidence_verification = {
            "status": "not_applicable",
            "review_required": False,
        }

    actual_value = field["extracted_value"]

    if field_name == "amount" and isinstance(actual_value, dict):
        actual_value = actual_value["amount"]

    expected = scenario["expected_value"]
    status = field["status"]

    matching_findings = [
        finding
        for finding in validation["findings"]
        if finding["field"] == field_name
    ]

    validation_codes = [
        finding["code"] for finding in matching_findings
    ]

    if expected is None and actual_value is None:
        value_match = "not_comparable"
    elif expected is not None and actual_value is not None:
        value_match = (
            "match" if expected == actual_value else "mismatch"
        )
    else:
        value_match = "mismatch"

    # Ground-truth annotations establish the expected source value.
    if (
        scenario["controlled_error"]
        and value_match == "mismatch"
    ):
        observed_attribution = "extraction_error"

    elif (
        value_match == "match"
        and validation_codes
        and status == "extracted"
    ):
        observed_attribution = "validation_issue"

    elif (
        value_match == "match"
        and not validation_codes
        and status == "extracted"
    ):
        observed_attribution = "none"

    else:
        observed_attribution = "undetermined"

    results.append({
        "sample_id": scenario["sample_id"],
        "scenario": scenario["scenario"],
        "field": field_name,
        "extraction_status": status,
        "actual_value": actual_value,
        "validation_codes": "|".join(validation_codes),
        "evidence_verification_status": evidence_verification["status"],
        "evidence_review_required": evidence_verification["review_required"],
        "value_match": value_match,
        "expected_attribution": scenario["expected_attribution"],
        "observed_attribution": observed_attribution,
        "attribution_match": (
            "yes"
            if observed_attribution == scenario["expected_attribution"]
            else "no"
        ),
        "application_attribution": (
            matching_findings[0]["attribution"]
            if matching_findings else "no_finding"
        ),
    })

output_path = BASE_DIR / "pipeline_evaluation_results.csv"

with output_path.open(
    "w", encoding="utf-8", newline=""
) as file:
    writer = csv.DictWriter(
        file,
        fieldnames=results[0].keys(),
    )
    writer.writeheader()
    writer.writerows(results)

for result in results:
    print(result)

matched = sum(
    result["attribution_match"] == "yes"
    for result in results
)

print(f"\nPipeline experiment agreement: {matched}/{len(results)}")
print(f"Results saved to: {output_path}")
