"""Business rules from the SRS, in one place.

All numbers come from Library Settings so the administrator can change policy
without code changes. The pure date/fine functions accept explicit values so
they can be unit tested without a database.
"""

import frappe
from frappe import _
from frappe.utils import add_days, cint, date_diff, flt, getdate, today

STUDENT = "Student"
NON_STUDENT = ("Alumni", "Teacher", "Parent", "General Public")
STAFF_ROLES = ("Librarian", "Library Administrator", "System Manager")
ADMIN_ROLES = ("Library Administrator", "System Manager")


def get_settings():
	return frappe.get_cached_doc("Library Settings")


# ------------------------------------------------------------------ dates and fines
def compute_due_date(issue_date, loan_days=14):
	"""Issue date is Day 1, so a 14-day loan issued on 1 Dec is due on 14 Dec."""
	return add_days(getdate(issue_date), cint(loan_days) - 1)


def compute_reminder_date(issue_date, reminder_day=13):
	"""Day 13 of possession (issue date = Day 1)."""
	return add_days(getdate(issue_date), cint(reminder_day) - 1)


def compute_overdue_days(due_date, on_date=None):
	"""Calendar days after the due date. Day 15 of a 14-day loan = 1 overdue day."""
	return max(0, date_diff(getdate(on_date or today()), getdate(due_date)))


def compute_fine(due_date, on_date=None, fine_per_day=5):
	"""Returns (overdue_days, amount). Overdue Fine = Overdue Days x rate."""
	days = compute_overdue_days(due_date, on_date)
	return days, days * flt(fine_per_day)


def compute_valid_until(start_date, validity_days=365):
	"""Joining date is Day 1; membership is valid up to and including Day 365."""
	return add_days(getdate(start_date), cint(validity_days) - 1)


# ------------------------------------------------------------------ members
def get_member_ids(member):
	"""A member's own ID plus any earlier IDs (alumni keep their student history)."""
	ids, current = [], member
	while current and current not in ids:
		ids.append(current)
		current = frappe.db.get_value("Library Member", current, "converted_from")
	return ids


def get_session_member(user=None):
	user = user or frappe.session.user
	if user == "Guest":
		return None
	return frappe.db.get_value("Library Member", {"user": user, "status": ["!=", "Converted"]}, "name")


def get_max_books(member_doc, settings=None):
	settings = settings or get_settings()
	if member_doc.member_category == "Teacher":
		return cint(settings.max_books_teacher) or cint(settings.max_books) or 2
	return cint(settings.max_books) or 2


def get_outstanding_fines(member):
	return flt(
		frappe.db.sql(
			"""select coalesce(sum(outstanding_amount), 0) from `tabLibrary Fine`
           where member in %(ids)s""",
			{"ids": get_member_ids(member)},
		)[0][0]
	)


def get_borrow_block_reason(member_doc, settings=None):
	"""None if the member may borrow; otherwise a message explaining why not."""
	settings = settings or get_settings()
	if member_doc.status != "Active":
		return _("Membership {0} is {1}.").format(member_doc.name, member_doc.status)
	if member_doc.member_category == STUDENT:
		if member_doc.academic_status != "Studying":
			return _("Student membership ended (academic status: {0}).").format(member_doc.academic_status)
	elif not member_doc.valid_until or getdate(member_doc.valid_until) < getdate(today()):
		return _("Membership expired on {0}. Please renew it first.").format(
			frappe.format(member_doc.valid_until, "Date")
		)
	limit = flt(settings.block_borrowing_fine_above)
	if limit > 0:
		outstanding = get_outstanding_fines(member_doc.name)
		if outstanding > limit:
			return _("Unpaid fines of {0} exceed the limit of {1}.").format(
				frappe.format(outstanding, "Currency"), frappe.format(limit, "Currency")
			)
	return None


# ------------------------------------------------------------------ books
def update_book_counts(book):
	rows = frappe.db.sql("select status, count(*) from `tabBook Copy` where book=%s group by status", book)
	counts = {status: cnt for status, cnt in rows}
	frappe.db.set_value(
		"Library Book",
		book,
		{
			"total_copies": sum(c for s, c in counts.items() if s != "Withdrawn"),
			"available_copies": counts.get("Available", 0),
			"issued_copies": counts.get("Issued", 0),
			"damaged_or_lost_copies": counts.get("Damaged", 0) + counts.get("Lost", 0),
		},
		update_modified=False,
	)


def membership_qr_svg(text, scale=4):
	"""QR code as an SVG data URI (pyqrcode ships with Frappe; SVG needs no extra libraries)."""
	import base64
	import io

	try:
		import pyqrcode

		buffer = io.BytesIO()
		pyqrcode.create(str(text), error="M").svg(
			buffer, scale=scale, xmldecl=False, module_color="#0b4a44", background="#ffffff", quiet_zone=2
		)
		return "data:image/svg+xml;base64," + base64.b64encode(buffer.getvalue()).decode()
	except Exception:
		frappe.log_error(title="Membership QR failed")
		return ""


def library_banner_data_uri():
	"""The Vangmayam banner embedded as a data URI, so PDFs never need to fetch it over HTTP."""
	import base64
	import os

	path = frappe.get_app_path("btmhss_library", "public", "images", "vangmayam_banner.jpg")
	if not os.path.exists(path):
		return ""
	with open(path, "rb") as fh:
		return "data:image/jpeg;base64," + base64.b64encode(fh.read()).decode()


def get_renewal_fee(member_category, settings=None):
	"""Renewal fee for a non-student category: the category's row in Library Settings, else the default."""
	if member_category not in NON_STUDENT:
		return 0
	settings = settings or get_settings()
	for row in settings.get("renewal_fees") or []:
		if row.member_category == member_category:
			return flt(row.fee)
	return flt(settings.get("renewal_fee_default"))
