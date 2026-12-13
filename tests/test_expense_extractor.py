import unittest

from backend.app.expense_extractor import extract_expense_fields


class TestExpenseAmountExtraction(unittest.TestCase):

    def test_missing_amount(self):
        result = extract_expense_fields(
            "EXPENSE REIMBURSEMENT REQUEST\nEmployee ID: EMP1002\nCurrency: INR"
        )
        amount = result["fields"]["amount"]
        self.assertEqual(amount["status"], "missing")
        self.assertIsNone(amount["extracted_value"])
        self.assertIsNone(amount["source_text"])
        self.assertIsNone(amount["source_line"])

    def test_malformed_amount(self):
        result = extract_expense_fields(
            "EXPENSE REIMBURSEMENT REQUEST\nEmployee ID: EMP1003\nAmount: INR ABC\nCurrency: INR"
        )
        amount = result["fields"]["amount"]
        self.assertEqual(amount["status"], "malformed")
        self.assertIsNone(amount["extracted_value"])
        self.assertEqual(amount["source_text"], "Amount: INR ABC")
        self.assertEqual(amount["source_line"], 3)

    def test_valid_amount(self):
        result = extract_expense_fields(
            "EXPENSE REIMBURSEMENT REQUEST\nEmployee ID: EMP1004\nAmount: INR 2500\nCurrency: INR"
        )
        amount = result["fields"]["amount"]
        self.assertEqual(amount["status"], "extracted")
        self.assertEqual(amount["extracted_value"], {
            "currency": "INR",
            "amount": 2500.0,
        })
        self.assertEqual(amount["source_text"], "Amount: INR 2500")
        self.assertEqual(amount["source_line"], 3)


if __name__ == "__main__":
    unittest.main(verbosity=2)
