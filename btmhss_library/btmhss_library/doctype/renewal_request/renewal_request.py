# Copyright (c) 2026, Zoul Technologies Pvt Ltd and contributors
# For license information, please see license.txt

import frappe
from frappe import _
from frappe.model.document import Document
from frappe.utils import add_days, cint, getdate, today

from btmhss_library.notifications import notify
from btmhss_library.utils import STAFF_ROLES, compute_due_date, get_settings


class RenewalRequest(Document):
	def validate(self):
		loan = frappe.get_doc("Book Loan", self.book_loan)
		self.current_due_date = loan.due_date
		if self.is_new():
			self.check_renewable(loan)
			if frappe.db.exists("Renewal Request", {"book_loan": loan.name, "status": "Pending"}):
				frappe.throw(_("A renewal request for this loan is already pending."))
		if not self.is_new() and self.has_value_changed("status"):
			frappe.only_for(STAFF_ROLES)
			if self.get_doc_before_save().status != "Pending":
				frappe.throw(_("This request has already been decided."))
			if self.status == "Approved":
				self.check_renewable(loan)
			self.decided_by = frappe.session.user

	def check_renewable(self, loan):
		"""SRS 4.3: no renewal beyond the limit or when another member reserved the book."""
		settings = get_settings()
		if loan.status != "Issued":
			frappe.throw(_("Only an issued book can be renewed."))
		if cint(loan.renewal_count) >= cint(settings.max_renewals):
			frappe.throw(_("Maximum renewals ({0}) reached.").format(settings.max_renewals))
		if not cint(settings.allow_overdue_renewal) and getdate(loan.due_date) < getdate(today()):
			frappe.throw(_("Overdue books cannot be renewed. Please return the book."))
		if frappe.db.exists(
			"Book Reservation", {"book": loan.book, "status": "Open", "member": ["!=", loan.member]}
		):
			frappe.throw(_("Another member has reserved this book, so it cannot be renewed."))

	def on_update(self):
		if not self.has_value_changed("status") or self.status == "Pending":
			return
		if self.status == "Approved":
			self.apply_renewal()
		notify("renewal_decision", self)

	def apply_renewal(self):
		settings = get_settings()
		loan = frappe.get_doc("Book Loan", self.book_loan)
		start = (
			getdate(today())
			if settings.renewal_period_from == "Renewal Date"
			else add_days(getdate(loan.due_date), 1)
		)
		new_due = compute_due_date(start, settings.loan_days)
		loan.update(
			{
				"due_date": new_due,
				"reminder_date": add_days(new_due, -(cint(settings.loan_days) - cint(settings.reminder_day))),
				"reminder_sent": 0,
				"overdue_notice_sent": 0,
				"renewal_count": cint(loan.renewal_count) + 1,
			}
		)
		loan.flags.ignore_permissions = True
		loan.save()
		self.db_set("new_due_date", new_due)
