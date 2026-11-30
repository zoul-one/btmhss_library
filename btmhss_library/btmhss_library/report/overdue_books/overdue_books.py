# Copyright (c) 2026, Zoul Technologies Pvt Ltd and contributors
# For license information, please see license.txt

import frappe
from frappe import _
from frappe.utils import flt, today

from btmhss_library.utils import get_settings


def execute(filters=None):
	filters = frappe._dict(filters or {})
	rate = flt(get_settings().fine_per_day)
	conditions = "and m.member_category = %(member_category)s" if filters.member_category else ""
	data = frappe.db.sql(
		f"""
		select l.name as loan, l.member, m.full_name, m.member_category, m.mobile,
			l.book_title, l.book_copy, l.issue_date, l.due_date,
			datediff(%(today)s, l.due_date) as overdue_days
		from `tabBook Loan` l join `tabLibrary Member` m on m.name = l.member
		where l.status = 'Issued' and l.due_date < %(today)s {conditions}
		order by l.due_date""",
		{"today": today(), **filters},
		as_dict=True,
	)
	for row in data:
		row.fine = row.overdue_days * rate
	columns = [
		{"label": _("Loan"), "fieldname": "loan", "fieldtype": "Link", "options": "Book Loan", "width": 140},
		{
			"label": _("Member"),
			"fieldname": "member",
			"fieldtype": "Link",
			"options": "Library Member",
			"width": 110,
		},
		{"label": _("Name"), "fieldname": "full_name", "width": 160},
		{"label": _("Category"), "fieldname": "member_category", "width": 110},
		{"label": _("Mobile"), "fieldname": "mobile", "width": 110},
		{"label": _("Book"), "fieldname": "book_title", "width": 200},
		{
			"label": _("Accession"),
			"fieldname": "book_copy",
			"fieldtype": "Link",
			"options": "Book Copy",
			"width": 100,
		},
		{"label": _("Due Date"), "fieldname": "due_date", "fieldtype": "Date", "width": 100},
		{"label": _("Days Overdue"), "fieldname": "overdue_days", "fieldtype": "Int", "width": 100},
		{"label": _("Fine to Date"), "fieldname": "fine", "fieldtype": "Currency", "width": 110},
	]
	return columns, data
