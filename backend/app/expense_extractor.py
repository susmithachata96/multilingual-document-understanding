import re


FIELD_PATTERNS = {
    "employee_id": r"Employee ID:\s*(.+)",
    "employee_name": r"Employee Name:\s*(.+)",
    "department": r"Department:\s*(.+)",
    "expense_date": r"Expense Date:\s*(.+)",
    "expense_category": r"Expense Category:\s*(.+)",
    "description": r"Description:\s*(.+)",
    "amount": r"Amount:\s*([A-Z]{3})\s*([0-9]+(?:\.[0-9]{1,2})?)",
    "currency": r"Currency:\s*([A-Z]{3})",
    "payment_method": r"Payment Method:\s*(.+)",
}


def extract_expense_fields(text: str) -> dict:
    fields = {}

    for field_name, pattern in FIELD_PATTERNS.items():
        match = re.search(pattern, text, flags=re.IGNORECASE)

        if not match:
            label = {
                "amount": "Amount",
            }.get(field_name)

            malformed_match = (
                re.search(
                    rf"^\s*{label}:.*$",
                    text,
                    flags=re.IGNORECASE | re.MULTILINE,
                )
                if label
                else None
            )

            fields[field_name] = {
                "extracted_value": None,
                "source_text": (
                    malformed_match.group(0).strip()
                    if malformed_match else None
                ),
                "status": (
                    "malformed"
                    if malformed_match else "missing"
                ),
                "source_line": (
                    text.count("\n", 0, malformed_match.start()) + 1
                    if malformed_match else None
                ),
            }
            continue

        if field_name == "amount":
            currency, amount = match.groups()
            value = {
                "currency": currency.upper(),
                "amount": float(amount),
            }
        else:
            value = match.group(1).strip()

        fields[field_name] = {
            "extracted_value": value,
            "source_text": match.group(0).strip(),
            "status": "extracted",
            "source_line": text.count("\n", 0, match.start()) + 1,
        }

    return {
        "document_type": "Expense Reimbursement",
        "fields": fields,
    }
