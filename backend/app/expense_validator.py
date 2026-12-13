from datetime import date, datetime


REQUIRED_FIELDS = [
    "employee_id",
    "employee_name",
    "department",
    "expense_date",
    "expense_category",
    "description",
    "amount",
    "currency",
    "payment_method",
]


def _parse_expense_date(value):
    if not isinstance(value, str):
        return None

    formats = [
        "%d %B %Y",
        "%d %b %Y",
        "%Y-%m-%d",
        "%d/%m/%Y",
    ]

    for date_format in formats:
        try:
            return datetime.strptime(value.strip(), date_format).date()
        except ValueError:
            continue

    return None


def validate_expense(extraction_result, reference_date=None):
    """
    Apply deterministic structural and consistency checks.

    Findings indicate validation outcomes, not proof that user-provided
    information is factually true or false.
    """
    if reference_date is None:
        reference_date = date.today()

    fields = extraction_result.get("fields", {})
    findings = []

    def add_finding(field_name, code, message, severity="error"):
        field = fields.get(field_name, {})
        findings.append({
            "field": field_name,
            "code": code,
            "message": message,
            "severity": severity,
            "source_line": field.get("source_line"),
            "source_text": field.get("source_text"),
            "source_location": field.get("source_location"),
            "processing_stage": "validation",
            "attribution": "undetermined",
            "origin_confirmed": False,
            "review_required": True,
        })

    for field_name in REQUIRED_FIELDS:
        field = fields.get(field_name)

        if field is None or field.get("status") == "missing":
            add_finding(
                field_name,
                "REQUIRED_FIELD_MISSING",
                f"Required field '{field_name}' is missing.",
            )
        elif field.get("status") == "malformed":
            add_finding(
                field_name,
                "FIELD_MALFORMED",
                f"Field '{field_name}' is present but could not be parsed.",
            )

    amount_field = fields.get("amount", {})
    amount = amount_field.get("extracted_value")

    if amount_field.get("status") == "extracted" and isinstance(amount, dict):
        numeric_amount = amount.get("amount")
        amount_currency = amount.get("currency")

        if not isinstance(numeric_amount, (int, float)):
            add_finding(
                "amount",
                "AMOUNT_NOT_NUMERIC",
                "The extracted amount is not numeric.",
            )
        elif numeric_amount <= 0:
            add_finding(
                "amount",
                "AMOUNT_NOT_POSITIVE",
                "The expense amount must be greater than zero.",
            )

        declared_currency = fields.get("currency", {}).get("extracted_value")

        if (
            isinstance(amount_currency, str)
            and isinstance(declared_currency, str)
            and amount_currency.upper() != declared_currency.upper()
        ):
            add_finding(
                "currency",
                "CURRENCY_MISMATCH",
                "The amount currency does not match the declared currency.",
            )

    date_field = fields.get("expense_date", {})
    if date_field.get("status") == "extracted":
        expense_date = _parse_expense_date(date_field.get("extracted_value"))

        if expense_date is None:
            add_finding(
                "expense_date",
                "INVALID_DATE_FORMAT",
                "The expense date could not be parsed using supported formats.",
            )
        elif expense_date > reference_date:
            add_finding(
                "expense_date",
                "FUTURE_EXPENSE_DATE",
                "The expense date is later than the reference date.",
            )

    return {
        "validation_status": "passed" if not findings else "review_required",
        "findings": findings,
        "factual_verification": "not_performed",
    }
