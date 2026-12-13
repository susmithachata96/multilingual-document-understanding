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


class TestExpenseValidation(unittest.TestCase):

    def validate_text(self, text):
        extraction = extract_expense_fields(text)
        return validate_expense(extraction, REFERENCE_DATE)

    def test_valid_document_passes(self):
        result = self.validate_text(VALID_DOCUMENT)
        self.assertEqual(result["validation_status"], "passed")
        self.assertEqual(result["findings"], [])

    def test_malformed_amount_requires_review(self):
        text = VALID_DOCUMENT.replace("Amount: INR 2500", "Amount: INR ABC")
        result = self.validate_text(text)
        self.assertEqual(result["validation_status"], "review_required")
        self.assertIn(
            "FIELD_MALFORMED",
            [finding["code"] for finding in result["findings"]]
        )

    def test_zero_amount_fails_positive_amount_rule(self):
        text = VALID_DOCUMENT.replace("Amount: INR 2500", "Amount: INR 0")
        result = self.validate_text(text)
        self.assertIn(
            "AMOUNT_NOT_POSITIVE",
            [finding["code"] for finding in result["findings"]]
        )

    def test_currency_mismatch_is_detected(self):
        text = VALID_DOCUMENT.replace("Currency: INR", "Currency: USD")
        result = self.validate_text(text)
        self.assertIn(
            "CURRENCY_MISMATCH",
            [finding["code"] for finding in result["findings"]]
        )

    def test_future_expense_date_is_detected(self):
        text = VALID_DOCUMENT.replace(
            "10 December 2026", "20 December 2026"
        )
        result = self.validate_text(text)
        self.assertIn(
            "FUTURE_EXPENSE_DATE",
            [finding["code"] for finding in result["findings"]]
        )


    def test_invalid_calendar_date_is_detected(self):
        text = VALID_DOCUMENT.replace(
            "10 December 2026", "32 December 2026"
        )
        result = self.validate_text(text)
        self.assertIn(
            "INVALID_DATE_FORMAT",
            [finding["code"] for finding in result["findings"]]
        )

    def test_factual_verification_is_not_claimed(self):
        result = self.validate_text(VALID_DOCUMENT)
        self.assertEqual(result["factual_verification"], "not_performed")


if __name__ == "__main__":
    unittest.main(verbosity=2)
