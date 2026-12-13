from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas

file_path = "test_documents/sample_expense.pdf"

pdf = canvas.Canvas(file_path, pagesize=A4)

pdf.setFont("Helvetica-Bold", 16)
pdf.drawString(70, 790, "EXPENSE REIMBURSEMENT REQUEST")

pdf.setFont("Helvetica", 12)
details = [
    "Employee ID: EMP1001",
    "Employee Name: Alex Morgan",
    "Department: Technology",
    "Expense Date: 10 December 2026",
    "Expense Category: Business Travel",
    "Description: Client meeting travel",
    "Amount: INR 2500",
    "Currency: INR",
    "Payment Method: Personal Card",
]

y = 745
for line in details:
    pdf.drawString(70, y, line)
    y -= 30

pdf.save()

print(f"Created synthetic PDF: {file_path}")
