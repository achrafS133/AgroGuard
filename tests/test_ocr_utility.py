"""
tests/test_ocr_utility.py
=========================
Unit tests for the AzureDocIntelParser class (ocr_utility.py).
These tests mock the HTTP calls so they run without Azure credentials.
"""

import unittest
from unittest.mock import patch, MagicMock
import json

# Import the class under test
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from agroguard.ocr_utility import AzureDocIntelParser, OCRAnalysisError


class TestAzureDocIntelParser(unittest.TestCase):
    """Tests for AzureDocIntelParser."""

    def setUp(self):
        self.parser = AzureDocIntelParser(
            endpoint="https://test.cognitiveservices.azure.com",
            api_key="fake-key",
        )

    # ----- _extract_table_data -----

    def test_extract_table_data_single_table(self):
        """A well-formed OCR response with one table should produce rows."""
        fake_result = {
            "analyzeResult": {
                "tables": [
                    {
                        "rowCount": 3,
                        "columnCount": 3,
                        "cells": [
                            # Header row
                            {"rowIndex": 0, "columnIndex": 0, "content": "Produit"},
                            {"rowIndex": 0, "columnIndex": 1, "content": "Prix Min"},
                            {"rowIndex": 0, "columnIndex": 2, "content": "Prix Max"},
                            # Data row 1
                            {"rowIndex": 1, "columnIndex": 0, "content": "Tomato"},
                            {"rowIndex": 1, "columnIndex": 1, "content": "4.5"},
                            {"rowIndex": 1, "columnIndex": 2, "content": "6.0"},
                            # Data row 2
                            {"rowIndex": 2, "columnIndex": 0, "content": "Potato"},
                            {"rowIndex": 2, "columnIndex": 1, "content": "3.0"},
                            {"rowIndex": 2, "columnIndex": 2, "content": "4.2"},
                        ],
                    }
                ]
            }
        }
        rows = self.parser._extract_table_data(fake_result)
        self.assertEqual(len(rows), 2)
        self.assertEqual(rows[0]["Produit"], "Tomato")
        self.assertEqual(rows[0]["Prix Min"], "4.5")
        self.assertEqual(rows[1]["Produit"], "Potato")

    def test_extract_table_data_no_tables(self):
        """An OCR response with no tables returns an empty list."""
        rows = self.parser._extract_table_data({"analyzeResult": {"tables": []}})
        self.assertEqual(rows, [])

    def test_extract_table_data_missing_cells(self):
        """Missing cells should produce empty-string values."""
        fake_result = {
            "analyzeResult": {
                "tables": [
                    {
                        "rowCount": 2,
                        "columnCount": 2,
                        "cells": [
                            {"rowIndex": 0, "columnIndex": 0, "content": "A"},
                            {"rowIndex": 0, "columnIndex": 1, "content": "B"},
                            # Row 1, only col 0 present
                            {"rowIndex": 1, "columnIndex": 0, "content": "x"},
                        ],
                    }
                ]
            }
        }
        rows = self.parser._extract_table_data(fake_result)
        self.assertEqual(len(rows), 1)
        self.assertEqual(rows[0]["A"], "x")
        self.assertEqual(rows[0]["B"], "")  # missing cell → empty string

    # ----- parse_market_image (mocked HTTP) -----

    @patch("agroguard.ocr_utility.requests")
    def test_parse_market_image_success(self, mock_requests):
        """Successful 202 → poll → succeeded flow."""
        # Submission
        submit_resp = MagicMock()
        submit_resp.status_code = 202
        submit_resp.headers = {"Operation-Location": "https://test/result/123"}
        mock_requests.post.return_value = submit_resp

        # Poll result
        poll_resp = MagicMock()
        poll_resp.json.return_value = {
            "status": "succeeded",
            "analyzeResult": {
                "tables": [
                    {
                        "rowCount": 2,
                        "columnCount": 2,
                        "cells": [
                            {"rowIndex": 0, "columnIndex": 0, "content": "Produit"},
                            {"rowIndex": 0, "columnIndex": 1, "content": "Prix Min"},
                            {"rowIndex": 1, "columnIndex": 0, "content": "Onion"},
                            {"rowIndex": 1, "columnIndex": 1, "content": "2.5"},
                        ],
                    }
                ]
            },
        }
        mock_requests.get.return_value = poll_resp

        rows = self.parser.parse_market_image(b"fake-binary")
        self.assertEqual(len(rows), 1)
        self.assertEqual(rows[0]["Produit"], "Onion")

    @patch("agroguard.ocr_utility.requests")
    def test_parse_market_image_submit_failure(self, mock_requests):
        """Non-202 submission should raise OCRAnalysisError."""
        resp = MagicMock()
        resp.status_code = 400
        resp.text = "Bad Request"
        mock_requests.post.return_value = resp

        with self.assertRaises(OCRAnalysisError):
            self.parser.parse_market_image(b"bad")

    @patch("agroguard.ocr_utility.requests")
    def test_parse_market_image_analysis_failed(self, mock_requests):
        """Status 'failed' during polling should raise OCRAnalysisError."""
        submit_resp = MagicMock()
        submit_resp.status_code = 202
        submit_resp.headers = {"Operation-Location": "https://test/result/456"}
        mock_requests.post.return_value = submit_resp

        poll_resp = MagicMock()
        poll_resp.json.return_value = {"status": "failed"}
        mock_requests.get.return_value = poll_resp

        with self.assertRaises(OCRAnalysisError):
            self.parser.parse_market_image(b"data")


if __name__ == "__main__":
    unittest.main()
