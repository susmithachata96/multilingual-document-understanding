import unittest

from backend.app.expense_extractor import extract_expense_fields


class TestExpenseAmountFormats(unittest.TestCase):

    def extract_amount(self, text):
        return extract_expense_fields(text)["fields"]["amount"]

    def test_inr_code(self):
        result = self.extract_amount("Amount: INR 1500")
        self.assertEqual(result["extracted_value"]["currency"], "INR")
        self.assertEqual(result["extracted_value"]["amount"], 1500.0)

    def test_comma_separated_inr(self):
        result = self.extract_amount("Amount: INR 1,500.00")
        self.assertEqual(result["extracted_value"]["amount"], 1500.0)
        self.assertEqual(result["extracted_value"]["currency"], "INR")

    def test_rupee_symbol(self):
        result = self.extract_amount("Amount: ₹1,500.00")
        self.assertEqual(result["extracted_value"]["currency"], "INR")
        self.assertEqual(result["extracted_value"]["amount"], 1500.0)

    def test_euro_symbol(self):
        result = self.extract_amount("Amount: €250.50")
        self.assertEqual(result["extracted_value"]["currency"], "EUR")
        self.assertEqual(result["extracted_value"]["amount"], 250.50)

    def test_pound_symbol(self):
        result = self.extract_amount("Amount: £250")
        self.assertEqual(result["extracted_value"]["currency"], "GBP")
        self.assertEqual(result["extracted_value"]["amount"], 250.0)

    def test_dollar_symbol(self):
        result = self.extract_amount("Amount: $250")
        self.assertEqual(result["extracted_value"]["currency"], "USD")
        self.assertEqual(result["extracted_value"]["amount"], 250.0)

    def test_malformed_amount_remains_malformed(self):
        result = self.extract_amount("Amount: INR ABC")
        self.assertEqual(result["status"], "malformed")
        self.assertIsNone(result["extracted_value"])

    def test_amount_without_currency_is_extracted_without_currency_code(self):
        result = self.extract_amount("Amount: 1500")
        self.assertEqual(result["status"], "extracted")
        self.assertEqual(result["extracted_value"], {
            "currency": None,
            "amount": 1500.0,
        })

    def test_currency_code_and_symbol_together(self):
        result = self.extract_amount("Amount: INR ₹1,500.00")
        self.assertEqual(result["status"], "extracted")
        self.assertEqual(result["extracted_value"], {
            "currency": "INR",
            "amount": 1500.0,
        })


if __name__ == "__main__":
    unittest.main(verbosity=2)
