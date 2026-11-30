# Copyright (c) 2026, Zoul Technologies Pvt Ltd and contributors
# For license information, please see license.txt

import frappe
from frappe import _

CATEGORIES = ("Student", "Alumni", "Teacher", "Parent", "General Public")


def execute(filters=None):
	filters = frappe._dict(filters or {})
	issues = frappe.db.sql(
		"""
		select date_format(l.issue_date, '%%Y-%%m') as month, l.member_category, count(*) as cnt
		from `tabBook Loan` l where l.issue_date between %(from_date)s and %(to_date)s
		group by month, l.member_category""",
		filters,
		as_dict=True,
	)
	returns = frappe.db.sql(
		"""
		select date_format(return_date, '%%Y-%%m') as month, count(*) as cnt
		from `tabBook Loan` where return_date between %(from_date)s and %(to_date)s
		group by month""",
		filters,
		as_dict=True,
	)
	renewals = frappe.db.sql(
		"""
		select date_format(modified, '%%Y-%%m') as month, count(*) as cnt
		from `tabRenewal Request` where status = 'Approved'
			and date(modified) between %(from_date)s and %(to_date)s
		group by month""",
		filters,
		as_dict=True,
	)

	rows = {}

	def row(month):
		return rows.setdefault(
			month,
			frappe._dict(
				month=month, issues=0, returns=0, renewals=0, **{frappe.scrub(c): 0 for c in CATEGORIES}
			),
		)

	for d in issues:
		r = row(d.month)
		r[frappe.scrub(d.member_category or "Student")] += d.cnt
		r.issues += d.cnt
	for d in returns:
		row(d.month).returns = d.cnt
	for d in renewals:
		row(d.month).renewals = d.cnt
	data = [rows[m] for m in sorted(rows)]

	columns = [{"label": _("Month"), "fieldname": "month", "width": 90}]
	columns += [
		{"label": _(c), "fieldname": frappe.scrub(c), "fieldtype": "Int", "width": 100} for c in CATEGORIES
	]
	columns += [
		{"label": _("Total Issues"), "fieldname": "issues", "fieldtype": "Int", "width": 100},
		{"label": _("Returns"), "fieldname": "returns", "fieldtype": "Int", "width": 90},
		{"label": _("Renewals"), "fieldname": "renewals", "fieldtype": "Int", "width": 90},
	]
	chart = {
		"data": {
			"labels": [d.month for d in data],
			"datasets": [
				{"name": _("Issues"), "values": [d.issues for d in data]},
				{"name": _("Returns"), "values": [d.returns for d in data]},
			],
		},
		"type": "line",
	}
	return columns, data, None, chart
