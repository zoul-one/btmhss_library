# Copyright (c) 2026, Zoul Technologies Pvt Ltd and contributors
# For license information, please see license.txt

import frappe
from frappe import _
from frappe.model.document import Document


class BookCategory(Document):
	def validate(self):
		if self.parent_category == self.name:
			frappe.throw(_("A category cannot be its own parent."))
		if self.parent_category and frappe.db.get_value(
			"Book Category", self.parent_category, "parent_category"
		):
			frappe.throw(_("Only two levels are allowed: category and subcategory."))
