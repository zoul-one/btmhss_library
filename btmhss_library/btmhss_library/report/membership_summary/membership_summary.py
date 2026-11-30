# Copyright (c) 2026, Zoul Technologies Pvt Ltd and contributors
# For license information, please see license.txt

import frappe
from frappe import _


def execute(filters=None):
	filters = frappe._dict(filters or {})
	data = frappe.db.sql(
		"""
		select m.member_category as category,
			sum(m.status = 'Active') as active, sum(m.status = 'Expired') as expired,
			sum(m.status = 'Suspended') as suspended,
			sum(m.joining_date between %(from_date)s and %(to_date)s) as new_members,
			(select count(*) from `tabMembership Renewal` r
				where r.member_category = m.member_category
				and r.renewal_date between %(from_date)s and %(to_date)s) as renewals,
			sum(exists(select 1 from `tabLibrary Fine` f
				where f.member = m.name and f.outstanding_amount > 0)) as with_fines
		from `tabLibrary Member` m where m.status != 'Converted'
		group by m.member_category order by m.member_category""",
		filters,
		as_dict=True,
	)
	columns = [
		{"label": _("Category"), "fieldname": "category", "width": 150},
		{"label": _("Active"), "fieldname": "active", "fieldtype": "Int", "width": 90},
		{"label": _("Expired"), "fieldname": "expired", "fieldtype": "Int", "width": 90},
		{"label": _("Suspended"), "fieldname": "suspended", "fieldtype": "Int", "width": 90},
		{"label": _("New in Period"), "fieldname": "new_members", "fieldtype": "Int", "width": 110},
		{"label": _("Renewals in Period"), "fieldname": "renewals", "fieldtype": "Int", "width": 130},
		{"label": _("With Unpaid Fines"), "fieldname": "with_fines", "fieldtype": "Int", "width": 130},
	]
	chart = {
		"data": {
			"labels": [d.category for d in data],
			"datasets": [{"name": _("Active"), "values": [d.active for d in data]}],
		},
		"type": "pie",
	}
	return columns, data, None, chart
