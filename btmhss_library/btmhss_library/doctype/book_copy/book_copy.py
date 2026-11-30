# Copyright (c) 2026, Zoul Technologies Pvt Ltd and contributors
# For license information, please see license.txt

import frappe
from frappe import _
from frappe.model.document import Document
from frappe.model.naming import getseries

from btmhss_library.utils import update_book_counts

MANUAL_STATUSES = ("Available", "Damaged", "Lost", "Withdrawn", "Reference Only")


class BookCopy(Document):
	def autoname(self):
		self.accession_number = (self.accession_number or "").strip()
		if not self.accession_number:
			self.accession_number = getseries("LIB-ACC-", 6)
		if frappe.db.exists("Book Copy", self.accession_number):
			frappe.throw(
				_("Accession number {0} already exists.").format(self.accession_number),
				frappe.DuplicateEntryError,
			)
		self.name = self.accession_number

	def validate(self):
		self.barcode = self.name or self.accession_number
		if not self.is_new() and self.has_value_changed("status"):
			open_loan = frappe.db.exists("Book Loan", {"book_copy": self.name, "status": "Issued"})
			if open_loan and self.status != "Issued":
				frappe.throw(_("This copy is on loan ({0}). Return it first.").format(open_loan))
			if not open_loan and self.status == "Issued":
				frappe.throw(_("Use the issue desk to issue a book."))

	def on_update(self):
		update_book_counts(self.book)

	def after_delete(self):
		update_book_counts(self.book)
