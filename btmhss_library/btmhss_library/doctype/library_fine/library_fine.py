# Copyright (c) 2026, Zoul Technologies Pvt Ltd and contributors
# For license information, please see license.txt

import frappe
from frappe import _
from frappe.model.document import Document
from frappe.utils import flt, today

from btmhss_library.utils import ADMIN_ROLES, compute_fine, get_settings


def sync_fine(loan, on_date=None, extra_charge=None, extra_charge_reason=None):
	"""Create or update the fine for one loan (SRS 5.2: per book, Rs.5 x overdue days).

	The fine is counted to the return date, or to today while the book is out.
	A fully waived fine stops accumulating.
	"""
	end_date = loan.return_date or on_date or today()
	days, amount = compute_fine(loan.due_date, end_date, get_settings().fine_per_day)
	loan.db_set("fine_amount", amount, update_modified=False)

	name = frappe.db.get_value("Library Fine", {"book_loan": loan.name})
	if not name and not days and not flt(extra_charge):
		return None
	fine = frappe.get_doc("Library Fine", name) if name else frappe.new_doc("Library Fine")
	if fine.status == "Waived" and not flt(extra_charge):
		return fine

	fine.update({"book_loan": loan.name, "member": loan.member, "overdue_days": days, "overdue_fine": amount})
	if extra_charge is not None and flt(extra_charge):
		fine.extra_charge = flt(extra_charge)
		fine.extra_charge_reason = extra_charge_reason
	fine.flags.ignore_permissions = True
	fine.save()
	return fine


class LibraryFine(Document):
	def validate(self):
		self.amount = flt(self.overdue_fine) + flt(self.extra_charge)
		self.paid_amount = flt(self.paid_amount)
		self.waived_amount = flt(self.waived_amount)
		self.outstanding_amount = max(0, self.amount - self.paid_amount - self.waived_amount)
		if self.outstanding_amount <= 0:
			self.status = "Waived" if self.waived_amount and not self.paid_amount else "Paid"
		elif self.paid_amount or self.waived_amount:
			self.status = "Partly Paid"
		else:
			self.status = "Unpaid"

	def update_paid_amount(self):
		self.paid_amount = flt(
			frappe.db.sql(
				"select coalesce(sum(amount), 0) from `tabFine Payment` where library_fine=%s", self.name
			)[0][0]
		)
		self.flags.ignore_permissions = True
		self.save()

	@frappe.whitelist()
	def waive(self, reason, amount=None):
		"""SRS 5.3: only authorised administrators, and a reason is mandatory."""
		frappe.only_for(ADMIN_ROLES)
		if not (reason or "").strip():
			frappe.throw(_("A reason is required to waive a fine."))
		amount = flt(amount) or self.outstanding_amount
		if amount <= 0 or amount > self.outstanding_amount:
			frappe.throw(_("Waiver must be between 0 and the outstanding amount."))
		self.waived_amount = flt(self.waived_amount) + amount
		self.waiver_reason = "\n".join(
			filter(None, [self.waiver_reason, f"{today()}: Rs.{amount} - {reason.strip()}"])
		)
		self.waived_by, self.waived_on = frappe.session.user, today()
		self.save()
