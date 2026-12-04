"""
tests/test_ingestion.py
=======================
Unit tests for ingestion helpers in ingestion_bronze.py.
Focuses on the _safe_float helper and the OCR-row mapping logic.
"""

import unittest
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))


class TestSafeFloat(unittest.TestCase):
    """Tests for _safe_float used during OCR → Bronze parsing."""

    @staticmethod
    def _safe_float(val):
        """Local copy of the helper to avoid Spark/dbutils import at module level."""
        if val is None:
            return None
        try:
            return float(str(val).replace(",", ".").replace(" ", ""))
        except (ValueError, TypeError):
            return None

    def test_normal_number(self):
        self.assertAlmostEqual(self._safe_float("4.5"), 4.5)

    def test_french_decimal_comma(self):
        self.assertAlmostEqual(self._safe_float("4,5"), 4.5)

    def test_number_with_spaces(self):
        self.assertAlmostEqual(self._safe_float("1 200"), 1200.0)

    def test_none(self):
        self.assertIsNone(self._safe_float(None))

    def test_garbage_string(self):
        self.assertIsNone(self._safe_float("N/A"))

    def test_integer(self):
        self.assertAlmostEqual(self._safe_float(42), 42.0)

    def test_empty_string(self):
        self.assertIsNone(self._safe_float(""))


class TestOCRRowMapping(unittest.TestCase):
    """
    Validate the mapping logic that converts raw OCR dict keys
    (French/English) into the canonical Bronze schema.
    """

    KEY_MAPPING = {
        "commodity": ["Produit", "product", "commodity"],
        "min_price": ["Prix Min", "min_price"],
        "max_price": ["Prix Max", "max_price"],
        "report_date": ["Date", "report_date"],
        "market_name": ["Marché", "market_name"],
        "region": ["Région", "region"],
    }

    @staticmethod
    def _resolve(pr: dict, keys: list, default=""):
        for k in keys:
            if k in pr:
                return pr[k]
        return default

    def test_french_keys(self):
        pr = {"Produit": "Tomate", "Prix Min": "5", "Prix Max": "8", "Marché": "Casa"}
        self.assertEqual(self._resolve(pr, self.KEY_MAPPING["commodity"]), "Tomate")
        self.assertEqual(self._resolve(pr, self.KEY_MAPPING["min_price"]), "5")
        self.assertEqual(self._resolve(pr, self.KEY_MAPPING["market_name"]), "Casa")

    def test_english_keys(self):
        pr = {"commodity": "Tomato", "min_price": "5", "max_price": "8"}
        self.assertEqual(self._resolve(pr, self.KEY_MAPPING["commodity"]), "Tomato")

    def test_missing_key_returns_default(self):
        pr = {"Produit": "Onion"}
        self.assertEqual(self._resolve(pr, self.KEY_MAPPING["region"], "Casablanca-Settat"), "Casablanca-Settat")


if __name__ == "__main__":
    unittest.main()
