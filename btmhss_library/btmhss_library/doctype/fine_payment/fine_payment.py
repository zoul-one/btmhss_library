# Copyright (c) 2026, Zoul Technologies Pvt Ltd and contributors
# For license information, please see license.txt

import frappe
from frappe import _
from frappe.model.document import Document
from frappe.utils import flt


class FinePayment(Document):
	def validate(self):
		if flt(self.amount) <= 0:
			frappe.throw(_("Amount must be more than zero."))
		if self.is_new():
			outstanding = flt(frappe.db.get_value("Library Fine", self.library_fine, "outstanding_amount"))
			if flt(self.amount) > outstanding:
				frappe.throw(_("Amount is more than the outstanding fine of {0}.").format(outstanding))
			self.received_by = frappe.session.user

	def after_insert(self):
		frappe.get_doc("Library Fine", self.library_fine).update_paid_amount()

	def after_delete(self):
		frappe.get_doc("Library Fine", self.library_fine).update_paid_amount()
