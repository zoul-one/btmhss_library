# Copyright (c) 2026, Zoul Technologies Pvt Ltd and contributors
# For license information, please see license.txt

import frappe
from frappe import _


def execute(filters=None):
	filters = frappe._dict(filters or {})
	conditions = "and m.member_category = %(member_category)s" if filters.member_category else ""
	data = frappe.db.sql(
		f"""
		select f.member, m.full_name, m.member_category, m.mobile, count(f.name) as fines,
			sum(f.amount) as amount, sum(f.paid_amount) as paid, sum(f.waived_amount) as waived,
			sum(f.outstanding_amount) as outstanding
		from `tabLibrary Fine` f join `tabLibrary Member` m on m.name = f.member
		where f.outstanding_amount > 0 {conditions}
		group by f.member, m.full_name, m.member_category, m.mobile
		order by outstanding desc""",
		filters,
		as_dict=True,
	)
	columns = [
		{
			"label": _("Member"),
			"fieldname": "member",
			"fieldtype": "Link",
			"options": "Library Member",
			"width": 120,
		},
		{"label": _("Name"), "fieldname": "full_name", "width": 180},
		{"label": _("Category"), "fieldname": "member_category", "width": 120},
		{"label": _("Mobile"), "fieldname": "mobile", "width": 110},
		{"label": _("Fines"), "fieldname": "fines", "fieldtype": "Int", "width": 70},
		{"label": _("Total"), "fieldname": "amount", "fieldtype": "Currency", "width": 100},
		{"label": _("Paid"), "fieldname": "paid", "fieldtype": "Currency", "width": 100},
		{"label": _("Waived"), "fieldname": "waived", "fieldtype": "Currency", "width": 100},
		{"label": _("Outstanding"), "fieldname": "outstanding", "fieldtype": "Currency", "width": 110},
	]
	return columns, data
