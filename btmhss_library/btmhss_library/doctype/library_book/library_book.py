# Copyright (c) 2026, Zoul Technologies Pvt Ltd and contributors
# For license information, please see license.txt

import frappe
from frappe import _
from frappe.model.document import Document
from frappe.utils import cint

from btmhss_library.utils import STAFF_ROLES, update_book_counts


class LibraryBook(Document):
	def validate(self):
		if self.isbn:
			self.isbn = self.isbn.replace("-", "").replace(" ", "").upper()
		if self.sub_category:
			parent = frappe.db.get_value("Book Category", self.sub_category, "parent_category")
			if parent != self.category:
				frappe.throw(
					_("Subcategory {0} does not belong to {1}.").format(self.sub_category, self.category)
				)

	@frappe.whitelist()
	def add_copies(
		self,
		count=1,
		shelf_number=None,
		rack_number=None,
		purchase_date=None,
		purchase_price=None,
		donated_by=None,
	):
		"""Creates N copies with auto accession numbers. Returns the new accession numbers."""
		frappe.only_for(STAFF_ROLES)
		count = cint(count)
		if not 1 <= count <= 200:
			frappe.throw(_("Add between 1 and 200 copies at a time."))
		names = []
		for _i in range(count):
			copy = frappe.get_doc(
				{
					"doctype": "Book Copy",
					"book": self.name,
					"shelf_number": shelf_number,
					"rack_number": rack_number,
					"purchase_date": purchase_date,
					"purchase_price": purchase_price,
					"donated_by": donated_by,
				}
			).insert()
			names.append(copy.name)
		update_book_counts(self.name)
		return names
