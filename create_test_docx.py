from docx import Document

file_path = "test_documents/sample_expense.docx"

document = Document()

document.add_heading("EXPENSE REIMBURSEMENT REQUEST", level=1)

details = [
    ("Employee ID", "EMP1002"),
    ("Employee Name", "Jordan Lee"),
    ("Department", "Finance"),
    ("Expense Date", "11 December 2026"),
    ("Expense Category", "Office Supplies"),
    ("Description", "Purchase of office stationery"),
    ("Amount", "INR 1800"),
    ("Currency", "INR"),
    ("Payment Method", "Personal Card"),
]

for label, value in details:
    document.add_paragraph(f"{label}: {value}")

document.save(file_path)

print(f"Created synthetic DOCX: {file_path}")
