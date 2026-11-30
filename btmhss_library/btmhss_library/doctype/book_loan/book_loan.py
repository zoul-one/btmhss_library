# Copyright (c) 2026, Zoul Technologies Pvt Ltd and contributors
# For license information, please see license.txt

import frappe
from frappe import _
from frappe.model.document import Document
from frappe.utils import flt, getdate, today

from btmhss_library.btmhss_library.doctype.library_fine.library_fine import sync_fine
from btmhss_library.notifications import notify
from btmhss_library.utils import (
	STAFF_ROLES,
	compute_due_date,
	compute_reminder_date,
	get_borrow_block_reason,
	get_max_books,
	get_settings,
	update_book_counts,
)


class BookLoan(Document):
	def validate(self):
		copy = frappe.db.get_value("Book Copy", self.book_copy, ["book", "book_title"], as_dict=True)
		if not copy:
			frappe.throw(_("Book copy {0} not found.").format(self.book_copy))
		self.book, self.book_title = copy.book, copy.book_title

		if self.is_new():
			if self.is_history_import():
				self.status = "Returned"
			else:
				self.validate_can_issue()
				self.status = "Issued"
			settings = get_settings()
			self.issue_date = getdate(self.issue_date or today())
			self.due_date = compute_due_date(self.issue_date, settings.loan_days)
			self.reminder_date = compute_reminder_date(self.issue_date, settings.reminder_day)
			self.issued_by = self.issued_by or frappe.session.user

	def is_history_import(self):
		"""Old returned loans brought in with Data Import keep their dates and skip the checks."""
		return bool(frappe.flags.in_import and self.return_date)

	def validate_can_issue(self):
		settings = get_settings()
		# lock the member and copy rows so two desks can't over-issue at the same moment
		frappe.db.get_value("Library Member", self.member, "name", for_update=True)
		member = frappe.get_doc("Library Member", self.member)
		reason = get_borrow_block_reason(member, settings)
		if reason:
			frappe.throw(reason, title=_("Cannot issue book"))

		limit = get_max_books(member, settings)
		open_loans = frappe.db.count("Book Loan", {"member": self.member, "status": "Issued"})
		if open_loans >= limit:
			frappe.throw(
				_("{0} already has {1} book(s). The limit is {2}.").format(
					member.full_name, open_loans, limit
				),
				title=_("Cannot issue book"),
			)

		status = frappe.db.get_value("Book Copy", self.book_copy, "status", for_update=True)
		if status != "Available":
			frappe.throw(
				_("Copy {0} is {1}, not available.").format(self.book_copy, status),
				title=_("Cannot issue book"),
			)

		reserved_by_other = frappe.db.exists(
			"Book Reservation", {"book": self.book, "status": "Open", "member": ["!=", self.member]}
		)
		available = frappe.db.get_value("Library Book", self.book, "available_copies") or 0
		if reserved_by_other and available <= 1:
			frappe.msgprint(
				_("Note: this title has an open reservation by another member."), indicator="orange"
			)

	def after_insert(self):
		if self.status != "Issued":
			return
		frappe.db.set_value("Book Copy", self.book_copy, "status", "Issued")
		update_book_counts(self.book)
		reservation = frappe.db.get_value(
			"Book Reservation", {"book": self.book, "member": self.member, "status": "Open"}
		)
		if reservation:
			frappe.db.set_value("Book Reservation", reservation, "status", "Fulfilled")
		notify("issue", self)

	def on_trash(self):
		frappe.throw(_("Loans are permanent records and cannot be deleted."))

	# ------------------------------------------------------------ actions
	@frappe.whitelist()
	def return_book(self, return_date=None):
		frappe.only_for(STAFF_ROLES)
		if self.status != "Issued":
			frappe.throw(_("This loan is already {0}.").format(self.status))
		return_date = getdate(return_date or today())
		if return_date < getdate(self.issue_date):
			frappe.throw(_("Return date cannot be before the issue date."))

		self.status, self.return_date, self.returned_to = "Returned", return_date, frappe.session.user
		self.save()
		frappe.db.set_value("Book Copy", self.book_copy, "status", "Available")
		update_book_counts(self.book)

		fine = sync_fine(self)
		self.reload()
		notify("return", self)
		if fine and flt(fine.amount):
			notify("fine", fine)
		return {"fine": flt(fine.amount) if fine else 0, "fine_name": fine.name if fine else None}

	@frappe.whitelist()
	def mark_lost(self, replacement_charge=0, reason=None):
		frappe.only_for(STAFF_ROLES)
		if self.status != "Issued":
			frappe.throw(_("Only an issued book can be marked lost."))
		self.status = "Lost"
		self.save()
		frappe.db.set_value("Book Copy", self.book_copy, "status", "Lost")
		update_book_counts(self.book)
		fine = sync_fine(
			self, extra_charge=flt(replacement_charge), extra_charge_reason=reason or _("Book lost")
		)
		if fine:
			notify("fine", fine)
		return fine.name if fine else None
