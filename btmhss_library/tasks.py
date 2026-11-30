"""Scheduled jobs (see hooks.scheduler_events)."""

import frappe
from frappe.utils import add_days, cint, today

from btmhss_library.notifications import notify
from btmhss_library.utils import NON_STUDENT, get_settings


def _each(doctype, filters, fn):
	for name in frappe.get_all(doctype, filters=filters, pluck="name"):
		try:
			fn(frappe.get_doc(doctype, name))
			frappe.db.commit()
		except Exception:
			frappe.db.rollback()
			frappe.log_error(title=f"Library job failed for {doctype} {name}")


# ------------------------------------------------------------------ 00:30
def daily_maintenance():
	update_overdue_fines()
	expire_memberships()


def update_overdue_fines():
	from btmhss_library.btmhss_library.doctype.library_fine.library_fine import sync_fine

	_each("Book Loan", {"status": "Issued", "due_date": ["<", today()]}, sync_fine)


def expire_memberships():
	def expire(member):
		member.db_set("status", "Expired")
		notify("expiry", member)

	_each(
		"Library Member",
		{
			"member_category": ["in", NON_STUDENT],
			"status": "Active",
			"valid_until": ["<", today()],
		},
		expire,
	)


# ------------------------------------------------------------------ 08:00
def daily_notifications():
	send_due_reminders()
	send_overdue_notices()
	send_renewal_alerts()


def send_due_reminders():
	"""Day 13 reminder. '<=' catches a day the scheduler missed; due date not yet passed."""

	def remind(loan):
		notify("due_reminder", loan)
		loan.db_set("reminder_sent", 1)

	_each(
		"Book Loan",
		{
			"status": "Issued",
			"reminder_sent": 0,
			"reminder_date": ["<=", today()],
			"due_date": [">=", today()],
		},
		remind,
	)


def send_overdue_notices():
	def overdue(loan):
		notify("overdue", loan)
		loan.db_set("overdue_notice_sent", 1)

	_each("Book Loan", {"status": "Issued", "overdue_notice_sent": 0, "due_date": ["<", today()]}, overdue)


def send_renewal_alerts():
	"""Day 364 alert = (validity - alert_day) days before valid_until."""
	settings = get_settings()
	days_before = cint(settings.membership_validity_days) - cint(settings.renewal_alert_day)
	target = add_days(today(), max(days_before, 0))

	def alert(member):
		notify("renewal_reminder", member)
		member.db_set("renewal_alert_sent", 1)

	_each(
		"Library Member",
		{
			"member_category": ["in", NON_STUDENT],
			"status": "Active",
			"renewal_alert_sent": 0,
			"valid_until": ["between", [today(), target]],
		},
		alert,
	)
