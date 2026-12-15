import re


FIELD_PATTERNS = {
    "employee_id": r"Employee ID:\s*(.+)",
    "employee_name": r"Employee Name:\s*(.+)",
    "department": r"Department:\s*(.+)",
    "expense_date": r"Expense Date:\s*(.+)",
    "expense_category": r"Expense Category:\s*(.+)",
    "description": r"Description:\s*(.+)",
    "amount": r"Amount:\s*(?:(INR|USD|EUR|GBP)\s*)?([₹€£$])?\s*((?:[0-9]{1,3}(?:,[0-9]{3})+|[0-9]+)(?:\.[0-9]{1,2})?)",
    "currency": r"Currency:\s*([A-Z]{3})",
    "payment_method": r"Payment Method:\s*(.+)",
}


def find_source_location(source_text, source_segments):
    """Find the structural document location containing source evidence."""
    if not source_text or not source_segments:
        return None

    for segment in source_segments:
        if source_text in segment.get("text", ""):
            location = {
                key: value
                for key, value in segment.items()
                if key not in {"text", "cells"}
            }
            return location

    return None


def extract_expense_fields(text: str, source_segments=None) -> dict:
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

            source_text = (
                malformed_match.group(0).strip()
                if malformed_match else None
            )

            fields[field_name] = {
                "extracted_value": None,
                "source_text": source_text,
                "status": "malformed" if malformed_match else "missing",
                "source_line": (
                    text.count("\n", 0, malformed_match.start()) + 1
                    if malformed_match else None
                ),
                "source_location": find_source_location(
                    source_text, source_segments
                ),
            }
            continue

        if field_name == "amount":
            currency_code, currency_symbol, amount = match.groups()

            symbol_currencies = {
                "₹": "INR",
                "€": "EUR",
                "£": "GBP",
                "$": "USD",
            }

            currency = (
                currency_code.upper()
                if currency_code
                else symbol_currencies.get(currency_symbol)
            )

            value = {
                "currency": currency,
                "amount": float(amount.replace(",", "")),
            }
        else:
            value = match.group(1).strip()

        source_text = match.group(0).strip()

        fields[field_name] = {
            "extracted_value": value,
            "source_text": source_text,
            "status": "extracted",
            "source_line": text.count("\n", 0, match.start()) + 1,
            "source_location": find_source_location(
                source_text, source_segments
            ),
        }

    return {
        "document_type": "Expense Reimbursement",
        "fields": fields,
    }
