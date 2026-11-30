# Copyright (c) 2026, Zoul Technologies Pvt Ltd and contributors
# For license information, please see license.txt

import frappe
from frappe import _

CATEGORIES = ("Student", "Alumni", "Teacher", "Parent", "General Public")
GROUP_FIELDS = {"Book Category": "b.category", "Author": "b.author", "Language": "b.language"}


def execute(filters=None):
	filters = frappe._dict(filters or {})
	group_field = GROUP_FIELDS.get(filters.group_by, "b.category")  # whitelisted, never user text
	rows = frappe.db.sql(
		f"""
		select {group_field} as label, l.member_category, count(*) as cnt,
			count(distinct l.member) as readers
		from `tabBook Loan` l join `tabLibrary Book` b on b.name = l.book
		where l.issue_date between %(from_date)s and %(to_date)s
		group by {group_field}, l.member_category""",
		filters,
		as_dict=True,
	)

	table = {}
	for d in rows:
		r = table.setdefault(
			d.label, frappe._dict(label=d.label, total=0, **{frappe.scrub(c): 0 for c in CATEGORIES})
		)
		r[frappe.scrub(d.member_category or "Student")] += d.cnt
		r.total += d.cnt
	data = sorted(table.values(), key=lambda r: r.total, reverse=True)

	columns = [{"label": _(filters.group_by or "Book Category"), "fieldname": "label", "width": 200}]
	columns += [
		{"label": _(c), "fieldname": frappe.scrub(c), "fieldtype": "Int", "width": 100} for c in CATEGORIES
	]
	columns.append({"label": _("Total Loans"), "fieldname": "total", "fieldtype": "Int", "width": 100})
	top = data[:10]
	chart = {
		"data": {
			"labels": [str(d.label)[:20] for d in top],
			"datasets": [{"name": _(c), "values": [d[frappe.scrub(c)] for d in top]} for c in CATEGORIES],
		},
		"type": "bar",
		"barOptions": {"stacked": 1},
	}
	return columns, data, None, chart
