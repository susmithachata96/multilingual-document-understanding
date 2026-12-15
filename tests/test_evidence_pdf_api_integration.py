import io
import unittest
from unittest.mock import patch

from reportlab.pdfgen import canvas
from fastapi.testclient import TestClient

from backend.app.main import app


def make_pdf(amount_line=None):
    buffer = io.BytesIO()
    pdf = canvas.Canvas(buffer)

    lines = [
        "EXPENSE REIMBURSEMENT REQUEST",
        "Employee ID: EMP1001",
        "Employee Name: Test Employee",
        "Department: Engineering",
        "Expense Date: 10 December 2026",
        "Expense Category: Travel",
        "Description: Business travel",
    ]

    if amount_line is not None:
        lines.append(amount_line)

    lines.extend([
        "Currency: INR",
        "Payment Method: Card",
    ])

    y = 800
    for line in lines:
        pdf.drawString(60, y, line)
        y -= 25

    pdf.save()
    return buffer.getvalue()


class TestEvidenceVerificationPDFAPI(unittest.TestCase):

    def setUp(self):
        self.client = TestClient(app)

    @patch("backend.app.main.classify_document")
    @patch("backend.app.main.identify_language")
    def upload_pdf(self, amount_line, mock_language, mock_classifier):
        mock_language.return_value = {
            "language_code": "en",
            "model_score": 1.0,
            "model": "fastText lid.176.ftz",
        }
        mock_classifier.return_value = {
            "category": "Expense Reimbursement",
            "confidence": 1.0,
        }

        return self.client.post(
            "/documents/extract",
            files={
                "file": (
                    "expense.pdf",
                    make_pdf(amount_line),
                    "application/pdf",
                )
            },
        )

    def test_valid_pdf_amount_has_consistent_evidence(self):
        response = self.upload_pdf("Amount: INR 1500")
        self.assertEqual(response.status_code, 200)

        document = response.json()["document"]
        evidence = document["expense_evidence_verification"]

        self.assertEqual(evidence["status"], "consistent")
        self.assertFalse(evidence["review_required"])

        amount = document["expense_extraction"]["fields"]["amount"]
        self.assertEqual(amount["extracted_value"]["amount"], 1500.0)
        self.assertEqual(amount["source_location"]["source_type"], "pdf_page")
        self.assertEqual(amount["source_location"]["page_number"], 1)

    def test_malformed_pdf_amount_requires_review(self):
        response = self.upload_pdf("Amount: INR ABC")
        self.assertEqual(response.status_code, 200)

        evidence = response.json()["document"]["expense_evidence_verification"]

        self.assertEqual(evidence["status"], "unverifiable")
        self.assertTrue(evidence["review_required"])
        self.assertEqual(evidence["attribution"], "undetermined")

    def test_missing_pdf_amount_requires_review(self):
        response = self.upload_pdf(None)
        self.assertEqual(response.status_code, 200)

        document = response.json()["document"]
        evidence = document["expense_evidence_verification"]

        self.assertEqual(evidence["status"], "unverifiable")
        self.assertTrue(evidence["review_required"])

        amount = document["expense_extraction"]["fields"]["amount"]
        self.assertIsNone(amount["extracted_value"])


if __name__ == "__main__":
    unittest.main(verbosity=2)
