# Copyright (c) 2026, Zoul Technologies Pvt Ltd and contributors
# For license information, please see license.txt

import frappe
from frappe import _
from frappe.model.document import Document


class BookReservation(Document):
	def validate(self):
		if self.is_new() and frappe.db.exists(
			"Book Reservation", {"book": self.book, "member": self.member, "status": "Open"}
		):
			frappe.throw(_("This member already has an open reservation for this book."))
