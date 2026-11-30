"""Pure rule tests from the SRS examples. Run: bench --site <site> run-tests --module btmhss_library.tests.test_rules"""

import unittest
from datetime import date

from btmhss_library.utils import (
	compute_due_date,
	compute_fine,
	compute_reminder_date,
	compute_valid_until,
)


class TestLibraryRules(unittest.TestCase):
	def test_due_date_is_day_14(self):
		self.assertEqual(compute_due_date("2026-12-01", 14), date(2026, 12, 14))

	def test_reminder_on_day_13(self):
		self.assertEqual(compute_reminder_date("2026-12-01", 13), date(2026, 12, 13))

	def test_fine_table_from_srs(self):
		due = "2026-12-14"
		expected = {
			"2026-12-14": (0, 0),
			"2026-12-15": (1, 5),
			"2026-12-17": (3, 15),
			"2026-12-21": (7, 35),
			"2026-12-24": (10, 50),
		}
		for returned, result in expected.items():
			self.assertEqual(compute_fine(due, returned, 5), result, returned)

	def test_early_return_has_no_fine(self):
		self.assertEqual(compute_fine("2026-12-14", "2026-12-05", 5), (0, 0))

	def test_validity_365_days_inclusive(self):
		self.assertEqual(compute_valid_until("2026-01-01", 365), date(2026, 12, 31))
