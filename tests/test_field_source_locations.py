import unittest

from backend.app.document_processor import extract_text
from backend.app.expense_extractor import extract_expense_fields


class TestFieldSourceLocations(unittest.TestCase):

    def test_pdf_fields_have_page_locations(self):
        document = extract_text("test_documents/sample_expense.pdf")
        result = extract_expense_fields(
            document["text"], document["source_segments"]
        )

        self.assertEqual(len(result["fields"]), 9)

        for field in result["fields"].values():
            self.assertEqual(
                field["source_location"],
                {"source_type": "pdf_page", "page_number": 1},
            )

    def test_docx_fields_have_paragraph_locations(self):
        document = extract_text("test_documents/sample_expense.docx")
        result = extract_expense_fields(
            document["text"], document["source_segments"]
        )

        expected_paragraphs = {
            "employee_id": 2,
            "employee_name": 3,
            "department": 4,
            "expense_date": 5,
            "expense_category": 6,
            "description": 7,
            "amount": 8,
            "currency": 9,
            "payment_method": 10,
        }

        for field_name, paragraph_number in expected_paragraphs.items():
            self.assertEqual(
                result["fields"][field_name]["source_location"],
                {
                    "source_type": "docx_paragraph",
                    "paragraph_number": paragraph_number,
                },
            )

    def test_malformed_amount_retains_source_location(self):
        text = "EXPENSE REIMBURSEMENT REQUEST\nAmount: INR ABC"
        segments = [{
            "source_type": "pdf_page",
            "page_number": 2,
            "text": text,
        }]

        result = extract_expense_fields(text, segments)
        amount = result["fields"]["amount"]

        self.assertEqual(amount["status"], "malformed")
        self.assertEqual(
            amount["source_location"],
            {"source_type": "pdf_page", "page_number": 2},
        )

    def test_missing_amount_has_no_source_location(self):
        text = "EXPENSE REIMBURSEMENT REQUEST\nEmployee ID: EMP1001"
        segments = [{
            "source_type": "pdf_page",
            "page_number": 1,
            "text": text,
        }]

        result = extract_expense_fields(text, segments)
        amount = result["fields"]["amount"]

        self.assertEqual(amount["status"], "missing")
        self.assertIsNone(amount["source_location"])


if __name__ == "__main__":
    unittest.main(verbosity=2)
