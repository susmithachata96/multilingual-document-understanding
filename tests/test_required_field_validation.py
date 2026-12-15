import unittest
from datetime import date

from backend.app.expense_extractor import extract_expense_fields
from backend.app.expense_validator import validate_expense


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

REQUIRED_FIELD_LINES = {
    "employee_id": "Employee ID: EMP1001",
    "employee_name": "Employee Name: Alex Morgan",
    "department": "Department: Technology",
    "expense_date": "Expense Date: 10 December 2026",
    "expense_category": "Expense Category: Business Travel",
    "description": "Description: Client meeting travel",
    "amount": "Amount: INR 2500",
    "currency": "Currency: INR",
    "payment_method": "Payment Method: Personal Card",
}


class TestRequiredFieldValidation(unittest.TestCase):

    def test_each_missing_required_field_requires_review_without_blame(self):
        for field_name, source_line in REQUIRED_FIELD_LINES.items():
            with self.subTest(field=field_name):
                text = VALID_DOCUMENT.replace(source_line + "\n", "")
                extraction = extract_expense_fields(text)

                self.assertEqual(
                    extraction["fields"][field_name]["status"],
                    "missing"
                )

                result = validate_expense(
                    extraction,
                    reference_date=REFERENCE_DATE
                )

                finding = next(
                    (
                        item for item in result["findings"]
                        if item["field"] == field_name
                    ),
                    None
                )

                self.assertIsNotNone(finding)
                self.assertEqual(
                    finding["code"],
                    "REQUIRED_FIELD_MISSING"
                )
                self.assertEqual(
                    finding["attribution"],
                    "undetermined"
                )
                self.assertFalse(finding["origin_confirmed"])
                self.assertTrue(finding["review_required"])
                self.assertEqual(
                    result["validation_status"],
                    "review_required"
                )


if __name__ == "__main__":
    unittest.main(verbosity=2)
