# Copyright (c) 2026, Zoul Technologies Pvt Ltd and contributors
# For license information, please see license.txt

import frappe
from frappe import _
from frappe.model.document import Document
from frappe.utils import add_days, cint, flt, getdate, today

from btmhss_library.utils import NON_STUDENT, compute_valid_until, get_renewal_fee, get_settings


class MembershipRenewal(Document):
	def validate(self):
		if not self.is_new():
			return
		member = frappe.get_doc("Library Member", self.member)
		if member.member_category not in NON_STUDENT:
			frappe.throw(_("Student memberships follow academic status and are not renewed."))
		if member.status in ("Suspended", "Converted"):
			frappe.throw(_("Cannot renew a {0} membership.").format(member.status))
		if cint(self.fee_waived):
			self.fee = 0
		elif not flt(self.fee):
			self.fee = get_renewal_fee(member.member_category)
		self.old_valid_until = member.valid_until
		start = getdate(self.renewal_date or today())
		# renewing early adds a full period after the current expiry, so no days are lost
		if member.valid_until and getdate(member.valid_until) >= start:
			start = add_days(getdate(member.valid_until), 1)
		self.new_valid_until = compute_valid_until(start, get_settings().membership_validity_days)

	def after_insert(self):
		frappe.db.set_value(
			"Library Member",
			self.member,
			{"valid_until": self.new_valid_until, "status": "Active", "renewal_alert_sent": 0},
		)

	def on_trash(self):
		frappe.throw(_("Renewal history cannot be deleted."))
