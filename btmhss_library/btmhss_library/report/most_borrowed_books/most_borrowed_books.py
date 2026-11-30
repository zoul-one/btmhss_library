# Copyright (c) 2026, Zoul Technologies Pvt Ltd and contributors
# For license information, please see license.txt

import frappe
from frappe import _
from frappe.utils import cint


def execute(filters=None):
	filters = frappe._dict(filters or {})
	order = "asc" if filters.order == "Least borrowed" else "desc"  # never user text in SQL
	conditions = "where b.category = %(category)s" if filters.category else ""
	data = frappe.db.sql(
		f"""
		select b.name as book, b.title, b.author, b.category, b.total_copies,
			count(l.name) as loans
		from `tabLibrary Book` b
		left join `tabBook Loan` l on l.book = b.name
			and l.issue_date between %(from_date)s and %(to_date)s
		{conditions}
		group by b.name, b.title, b.author, b.category, b.total_copies
		order by loans {order}, b.title
		limit {cint(filters.limit) or 25}""",
		filters,
		as_dict=True,
	)
	columns = [
		{
			"label": _("Book"),
			"fieldname": "book",
			"fieldtype": "Link",
			"options": "Library Book",
			"width": 110,
		},
		{"label": _("Title"), "fieldname": "title", "width": 240},
		{"label": _("Author"), "fieldname": "author", "width": 160},
		{"label": _("Category"), "fieldname": "category", "width": 150},
		{"label": _("Copies"), "fieldname": "total_copies", "fieldtype": "Int", "width": 80},
		{"label": _("Times Borrowed"), "fieldname": "loans", "fieldtype": "Int", "width": 120},
	]
	chart = {
		"data": {
			"labels": [d.title[:25] for d in data[:10]],
			"datasets": [{"name": _("Times Borrowed"), "values": [d.loans for d in data[:10]]}],
		},
		"type": "bar",
	}
	return columns, data, None, chart
