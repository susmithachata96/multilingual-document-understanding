import unittest
from datetime import date

from backend.app.expense_extractor import extract_expense_fields
from backend.app.expense_validator import validate_expense


class TestErrorAttribution(unittest.TestCase):

    def test_malformed_source_value_is_not_automatically_blamed(self):
        text = "EXPENSE REIMBURSEMENT REQUEST\nAmount: INR ABC"
        extraction = extract_expense_fields(text)
        result = validate_expense(extraction, date(2026, 12, 13))

        finding = next(
            item for item in result["findings"]
            if item["field"] == "amount"
        )

        self.assertEqual(finding["attribution"], "undetermined")
        self.assertFalse(finding["origin_confirmed"])
        self.assertTrue(finding["review_required"])
        self.assertEqual(finding["source_text"], "Amount: INR ABC")

    def test_future_date_requires_review_without_blame(self):
        text = (
            "EXPENSE REIMBURSEMENT REQUEST\n"
            "Expense Date: 20 December 2026"
        )
        extraction = extract_expense_fields(text)
        result = validate_expense(extraction, date(2026, 12, 13))

        finding = next(
            item for item in result["findings"]
            if item["code"] == "FUTURE_EXPENSE_DATE"
        )

        self.assertEqual(finding["attribution"], "undetermined")
        self.assertFalse(finding["origin_confirmed"])
        self.assertTrue(finding["review_required"])

    def test_finding_preserves_pdf_source_location(self):
        text = "EXPENSE REIMBURSEMENT REQUEST\nAmount: INR ABC"
        source_segments = [{
            "source_type": "pdf_page",
            "page_number": 2,
            "text": text,
        }]

        extraction = extract_expense_fields(text, source_segments)
        result = validate_expense(extraction, date(2026, 12, 13))

        finding = next(
            item for item in result["findings"]
            if item["field"] == "amount"
        )

        self.assertEqual(
            finding["source_location"],
            {"source_type": "pdf_page", "page_number": 2},
        )
        self.assertEqual(finding["source_text"], "Amount: INR ABC")

    def test_finding_preserves_docx_paragraph_location(self):
        text = "EXPENSE REIMBURSEMENT REQUEST" + chr(10) + "Amount: INR ABC"
        source_segments = [{
            "source_type": "docx_paragraph",
            "paragraph_number": 8,
            "text": "Amount: INR ABC",
        }]

        extraction = extract_expense_fields(text, source_segments)
        result = validate_expense(extraction, date(2026, 12, 13))

        finding = next(
            item for item in result["findings"]
            if item["field"] == "amount"
        )

        self.assertEqual(
            finding["source_location"],
            {
                "source_type": "docx_paragraph",
                "paragraph_number": 8,
            },
        )


if __name__ == "__main__":
    unittest.main(verbosity=2)
