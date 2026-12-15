import io
import unittest
from unittest.mock import patch

from docx import Document
from fastapi.testclient import TestClient

from backend.app.main import app


class TestNonExpenseAPIResponse(unittest.TestCase):

    def test_non_expense_document_has_no_expense_processing(self):
        document = Document()
        document.add_paragraph("LEAVE REQUEST")
        document.add_paragraph("Employee ID: EMP1001")

        buffer = io.BytesIO()
        document.save(buffer)

        client = TestClient(app)

        with patch(
            "backend.app.main.identify_language",
            return_value={
                "language_code": "en",
                "model_score": 1.0,
                "model": "fastText lid.176.ftz",
            },
        ):
            response = client.post(
                "/documents/extract",
                files={
                    "file": (
                        "leave.docx",
                        buffer.getvalue(),
                        "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
                    )
                },
            )

        self.assertEqual(response.status_code, 200)
        result = response.json()["document"]

        self.assertEqual(result["classification"]["category"], "Leave Request")
        self.assertIsNone(result["expense_extraction"])
        self.assertIsNone(result["expense_validation"])
        self.assertIsNone(result["expense_evidence_verification"])


if __name__ == "__main__":
    unittest.main(verbosity=2)
