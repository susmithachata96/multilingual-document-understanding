import unittest

from backend.app.evidence_verifier import verify_amount_evidence


def make_field(source_text, amount, currency="INR"):
    return {
        "source_text": source_text,
        "extracted_value": {
            "amount": amount,
            "currency": currency,
        },
    }


class TestAmountEvidenceVerification(unittest.TestCase):

    def test_matching_currency_code_and_amount(self):
        result = verify_amount_evidence(
            make_field("Amount: INR 1500", 1500.0)
        )
        self.assertEqual(result["status"], "consistent")
        self.assertFalse(result["review_required"])

    def test_controlled_amount_mismatch(self):
        result = verify_amount_evidence(
            make_field("Amount: INR 1500", 150.0)
        )
        self.assertEqual(result["status"], "mismatch")
        self.assertTrue(result["review_required"])
        self.assertEqual(result["attribution"], "undetermined")

    def test_currency_mismatch(self):
        result = verify_amount_evidence(
            make_field("Amount: INR 1500", 1500.0, "USD")
        )
        self.assertEqual(result["status"], "mismatch")

    def test_comma_separated_amount(self):
        result = verify_amount_evidence(
            make_field("Amount: INR 1,500.00", 1500.0)
        )
        self.assertEqual(result["status"], "consistent")

    def test_rupee_symbol(self):
        result = verify_amount_evidence(
            make_field("Amount: ₹1,500.00", 1500.0)
        )
        self.assertEqual(result["status"], "consistent")

    def test_unsupported_or_missing_currency(self):
        result = verify_amount_evidence(
            make_field("Amount: 1500", 1500.0)
        )
        self.assertEqual(result["status"], "unverifiable")
        self.assertTrue(result["review_required"])

    def test_malformed_source(self):
        result = verify_amount_evidence(
            make_field("Amount: INR ABC", 1500.0)
        )
        self.assertEqual(result["status"], "unverifiable")

    def test_missing_source(self):
        result = verify_amount_evidence(
            make_field(None, 1500.0)
        )
        self.assertEqual(result["status"], "unverifiable")

    def test_missing_extracted_value(self):
        result = verify_amount_evidence({
            "source_text": "Amount: INR 1500",
            "extracted_value": None,
        })
        self.assertEqual(result["status"], "unverifiable")

    def test_non_numeric_extracted_amount(self):
        result = verify_amount_evidence(
            make_field("Amount: INR 1500", "not-a-number")
        )
        self.assertEqual(result["status"], "unverifiable")

    def test_amount_without_currency_is_unverifiable(self):
        from backend.app.expense_extractor import extract_expense_fields

        field = extract_expense_fields("Amount: 1500")["fields"]["amount"]
        result = verify_amount_evidence(field)

        self.assertEqual(result["status"], "unverifiable")
        self.assertTrue(result["review_required"])
        self.assertEqual(result["attribution"], "undetermined")


if __name__ == "__main__":
    unittest.main(verbosity=2)
