"""
tests/test_global_indices.py
============================
Unit tests for the global index ingestion helpers.
The _parse_date function is copied here to avoid importing pyspark at test time.
"""

import unittest
import datetime
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))


# ---- Local copy of the helper (avoids pyspark import) ----
def _parse_date(d) -> datetime.date:
    """Best-effort date parser for API strings."""
    if isinstance(d, datetime.date):
        return d
    for fmt in ("%Y-%m-%d", "%Y/%m/%d", "%d/%m/%Y", "%Y"):
        try:
            return datetime.datetime.strptime(str(d).strip(), fmt).date()
        except ValueError:
            continue
    return datetime.date.today()


class TestParseDate(unittest.TestCase):
    """Tests for the _parse_date helper."""

    def test_iso_format(self):
        self.assertEqual(_parse_date("2025-06-15"), datetime.date(2025, 6, 15))

    def test_slash_format(self):
        self.assertEqual(_parse_date("2025/06/15"), datetime.date(2025, 6, 15))

    def test_european_format(self):
        self.assertEqual(_parse_date("15/06/2025"), datetime.date(2025, 6, 15))

    def test_year_only(self):
        self.assertEqual(_parse_date("2025"), datetime.date(2025, 1, 1))

    def test_already_date(self):
        d = datetime.date(2025, 3, 1)
        self.assertEqual(_parse_date(d), d)

    def test_unknown_format_returns_today(self):
        result = _parse_date("not-a-date")
        self.assertEqual(result, datetime.date.today())


if __name__ == "__main__":
    unittest.main()
