import unittest
from unittest.mock import patch

from backend.app import language_detector


class TestLanguageDetector(unittest.TestCase):

    @patch("backend.app.language_detector.model.predict")
    def test_returns_language_code_raw_model_score_and_model_name(self, mock_predict):
        mock_predict.return_value = (
            ("__label__te",),
            [1.0000596046447754],
        )

        result = language_detector.identify_language(
            "తెలుగు భాష పరీక్ష"
        )

        self.assertEqual(result["language_code"], "te")
        self.assertEqual(result["model_score"], 1.0000596046447754)
        self.assertEqual(result["model"], "fastText lid.176.ftz")
        mock_predict.assert_called_once_with("తెలుగు భాష పరీక్ష", k=1)

    def test_rejects_empty_text(self):
        for text in ("", " ", "\n\t"):
            with self.subTest(text=repr(text)):
                with self.assertRaises(ValueError):
                    language_detector.identify_language(text)

    @patch("backend.app.language_detector.model.predict")
    def test_normalizes_whitespace_before_prediction(self, mock_predict):
        mock_predict.return_value = (
            ("__label__en",),
            [0.95],
        )

        result = language_detector.identify_language(
            "  This   is\n a   test.  "
        )

        self.assertEqual(result["language_code"], "en")
        mock_predict.assert_called_once_with("This is a test.", k=1)


if __name__ == "__main__":
    unittest.main(verbosity=2)
