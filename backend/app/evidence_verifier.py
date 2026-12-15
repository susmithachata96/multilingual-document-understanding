import re
from decimal import Decimal, InvalidOperation


AMOUNT_PATTERN = re.compile(
    r"^\s*Amount\s*:\s*"
    r"(?:(INR|USD|EUR|GBP)\s*)?"
    r"([₹€£$])?\s*"
    r"((?:[0-9]{1,3}(?:,[0-9]{3})+|[0-9]+)(?:\.[0-9]{1,2})?)"
    r"\s*$",
    flags=re.IGNORECASE,
)

SYMBOL_CURRENCIES = {
    "₹": "INR",
    "€": "EUR",
    "£": "GBP",
    "$": "USD",
}


def verify_amount_evidence(field_data):
    """
    Compare an extracted amount with its preserved source evidence.

    This is an internal consistency check, not proof that the source
    document or the information it contains is factually correct.
    """
    if not isinstance(field_data, dict):
        return {
            "status": "unverifiable",
            "processing_stage": "evidence_consistency",
            "review_required": True,
            "attribution": "undetermined",
            "reason": "Amount field data is unavailable or invalid.",
        }

    source_text = field_data.get("source_text")
    extracted = field_data.get("extracted_value")

    if not isinstance(source_text, str) or not source_text.strip():
        return {
            "status": "unverifiable",
            "processing_stage": "evidence_consistency",
            "review_required": True,
            "attribution": "undetermined",
            "reason": "Preserved source evidence is unavailable.",
        }

    if not isinstance(extracted, dict):
        return {
            "status": "unverifiable",
            "processing_stage": "evidence_consistency",
            "review_required": True,
            "attribution": "undetermined",
            "reason": "Extracted amount is unavailable or invalid.",
        }

    match = AMOUNT_PATTERN.fullmatch(source_text)

    if not match:
        return {
            "status": "unverifiable",
            "processing_stage": "evidence_consistency",
            "review_required": True,
            "attribution": "undetermined",
            "reason": "Preserved source text could not be parsed by the evidence verifier.",
        }

    currency_code, currency_symbol, amount_text = match.groups()
    source_currency = (
        currency_code.upper()
        if currency_code
        else SYMBOL_CURRENCIES.get(currency_symbol)
    )

    if not source_currency:
        return {
            "status": "unverifiable",
            "processing_stage": "evidence_consistency",
            "review_required": True,
            "attribution": "undetermined",
            "reason": "Source evidence does not identify a supported currency.",
        }

    try:
        source_amount = Decimal(amount_text.replace(",", ""))
        extracted_amount = Decimal(str(extracted.get("amount")))
    except (InvalidOperation, TypeError, ValueError):
        return {
            "status": "unverifiable",
            "processing_stage": "evidence_consistency",
            "review_required": True,
            "attribution": "undetermined",
            "reason": "Source and extracted amounts could not be compared.",
        }

    extracted_currency = extracted.get("currency")
    if not isinstance(extracted_currency, str):
        extracted_currency = None
    else:
        extracted_currency = extracted_currency.upper()

    consistent = (
        source_amount == extracted_amount
        and source_currency == extracted_currency
    )

    return {
        "status": "consistent" if consistent else "mismatch",
        "processing_stage": "evidence_consistency",
        "review_required": not consistent,
        "attribution": "undetermined",
        "source_evidence_value": {
            "currency": source_currency,
            "amount": str(source_amount),
        },
        "extracted_value": {
            "currency": extracted_currency,
            "amount": str(extracted_amount),
        },
        "reason": (
            "Extracted amount agrees with preserved source evidence."
            if consistent
            else "Extracted amount or currency disagrees with preserved source evidence."
        ),
    }
