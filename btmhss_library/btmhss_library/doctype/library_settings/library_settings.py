# Copyright (c) 2026, Zoul Technologies Pvt Ltd and contributors
# For license information, please see license.txt

import frappe
from frappe import _
from frappe.model.document import Document
from frappe.utils import cint


class LibrarySettings(Document):
	def validate(self):
		if cint(self.reminder_day) >= cint(self.loan_days):
			frappe.throw(_("Reminder day must be before the last day of the loan."))
		if cint(self.renewal_alert_day) >= cint(self.membership_validity_days):
			frappe.throw(_("Renewal alert day must be before the last day of validity."))
		seen = set()
		for row in self.get("renewal_fees") or []:
			if row.member_category in seen:
				frappe.throw(
					_("Row {0}: {1} already has a renewal fee.").format(row.idx, row.member_category)
				)
			seen.add(row.member_category)
		for field in ("max_books", "loan_days", "membership_validity_days"):
			if cint(self.get(field)) < 1:
				frappe.throw(_("{0} must be at least 1.").format(self.meta.get_label(field)))
