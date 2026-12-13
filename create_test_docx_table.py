from docx import Document

file_path = "test_documents/sample_expense_table.docx"

document = Document()
document.add_heading("EXPENSE REIMBURSEMENT REQUEST", level=1)

details = [
    ("Employee ID", "EMP1003"),
    ("Employee Name", "Taylor Smith"),
    ("Department", "Operations"),
    ("Expense Date", "12 December 2026"),
    ("Expense Category", "Local Travel"),
    ("Description", "Travel for office meeting"),
    ("Amount", "INR 1200"),
    ("Currency", "INR"),
    ("Payment Method", "Personal Card"),
]

table = document.add_table(rows=1, cols=2)
table.style = "Table Grid"

table.rows[0].cells[0].text = "Field"
table.rows[0].cells[1].text = "Value"

for label, value in details:
    cells = table.add_row().cells
    cells[0].text = label
    cells[1].text = value

document.save(file_path)

print(f"Created table-based synthetic DOCX: {file_path}")
