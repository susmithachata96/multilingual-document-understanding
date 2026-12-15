import io
import unittest
from unittest.mock import patch

from docx import Document
from fastapi.testclient import TestClient

from backend.app.main import app


def make_docx(amount_line=None):
    document = Document()
    document.add_paragraph("EXPENSE REIMBURSEMENT REQUEST")
    document.add_paragraph("Employee ID: EMP1001")
    document.add_paragraph("Employee Name: Test Employee")
    document.add_paragraph("Department: Engineering")
    document.add_paragraph("Expense Date: 10 December 2026")
    document.add_paragraph("Expense Category: Travel")
    document.add_paragraph("Description: Business travel")
    if amount_line is not None:
        document.add_paragraph(amount_line)
    document.add_paragraph("Currency: INR")
    document.add_paragraph("Payment Method: Card")

    buffer = io.BytesIO()
    document.save(buffer)
    return buffer.getvalue()


class TestEvidenceVerificationAPI(unittest.TestCase):

    def setUp(self):
        self.client = TestClient(app)

    @patch("backend.app.main.classify_document")
    @patch("backend.app.main.identify_language")
    def upload_expense(self, amount_line, mock_language, mock_classifier):
        mock_language.return_value = {
            "language_code": "en",
            "model_score": 1.0,
            "model": "fastText lid.176.ftz",
        }
        mock_classifier.return_value = {
            "category": "Expense Reimbursement",
            "confidence": 1.0,
        }

        content = make_docx(amount_line)
        return self.client.post(
            "/documents/extract",
            files={
                "file": (
                    "expense.docx",
                    content,
                    "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
                )
            },
        )

    def test_valid_amount_returns_consistent_evidence(self):
        response = self.upload_expense("Amount: INR 1500")
        self.assertEqual(response.status_code, 200)

        document = response.json()["document"]
        evidence = document["expense_evidence_verification"]

        self.assertEqual(evidence["status"], "consistent")
        self.assertFalse(evidence["review_required"])
        self.assertEqual(evidence["attribution"], "undetermined")

        extracted = document["expense_extraction"]["fields"]["amount"]
        self.assertEqual(extracted["extracted_value"]["amount"], 1500.0)
        self.assertEqual(extracted["source_text"], "Amount: INR 1500")

        self.assertIn("expense_validation", document)

    def test_malformed_amount_returns_unverifiable_evidence(self):
        response = self.upload_expense("Amount: INR ABC")
        self.assertEqual(response.status_code, 200)

        document = response.json()["document"]
        evidence = document["expense_evidence_verification"]

        self.assertEqual(evidence["status"], "unverifiable")
        self.assertTrue(evidence["review_required"])
        self.assertEqual(evidence["attribution"], "undetermined")

    def test_missing_amount_returns_unverifiable_evidence(self):
        response = self.upload_expense(None)
        self.assertEqual(response.status_code, 200)

        document = response.json()["document"]
        evidence = document["expense_evidence_verification"]

        self.assertEqual(evidence["status"], "unverifiable")
        self.assertTrue(evidence["review_required"])
        self.assertEqual(evidence["attribution"], "undetermined")

        extracted = document["expense_extraction"]["fields"]["amount"]
        self.assertIsNone(extracted["extracted_value"])
        self.assertIsNone(extracted["source_text"])


if __name__ == "__main__":
    unittest.main(verbosity=2)
