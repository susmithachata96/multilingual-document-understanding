import tempfile
import unittest
from pathlib import Path

from docx import Document
from reportlab.pdfgen import canvas

from backend.app.document_processor import extract_text


class TestDocumentProcessor(unittest.TestCase):

    def test_pdf_text_extraction(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "sample.pdf"
            pdf = canvas.Canvas(str(path))
            pdf.drawString(72, 750, "EXPENSE REIMBURSEMENT REQUEST")
            pdf.drawString(72, 725, "Employee ID: EMP1001")
            pdf.save()

            result = extract_text(str(path))

            self.assertEqual(result["file_type"], ".pdf")
            self.assertIn("EXPENSE REIMBURSEMENT REQUEST", result["text"])
            self.assertIn("Employee ID: EMP1001", result["text"])
            self.assertFalse(result["is_empty"])

    def test_docx_paragraph_extraction(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "sample.docx"
            document = Document()
            document.add_paragraph("EXPENSE REIMBURSEMENT REQUEST")
            document.add_paragraph("Employee ID: EMP1001")
            document.save(path)

            result = extract_text(str(path))

            self.assertEqual(result["file_type"], ".docx")
            self.assertIn("EXPENSE REIMBURSEMENT REQUEST", result["text"])
            self.assertIn("Employee ID: EMP1001", result["text"])
            self.assertFalse(result["is_empty"])

    def test_docx_table_extraction(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "sample.docx"
            document = Document()
            table = document.add_table(rows=1, cols=2)
            table.cell(0, 0).text = "Employee ID"
            table.cell(0, 1).text = "EMP1001"
            document.save(path)

            result = extract_text(str(path))

            self.assertIn("Employee ID", result["text"])
            self.assertIn("EMP1001", result["text"])

    def test_empty_docx(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "empty.docx"
            Document().save(path)

            result = extract_text(str(path))

            self.assertTrue(result["is_empty"])
            self.assertEqual(result["text"], "")


if __name__ == "__main__":
    unittest.main(verbosity=2)
