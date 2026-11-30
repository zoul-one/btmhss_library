"""Row-level security: a portal member sees only their own records."""

import frappe

from btmhss_library.utils import get_member_ids, get_session_member

STAFF = {"Librarian", "Library Administrator", "Library Management", "System Manager", "Administrator"}


def _member_only(user):
	roles = set(frappe.get_roles(user))
	return "Library Member" in roles and not roles & STAFF


def _my_ids(user):
	member = get_session_member(user)
	return get_member_ids(member) if member else []


def _condition(user, doctype, field):
	user = user or frappe.session.user
	if not _member_only(user):
		return ""
	ids = _my_ids(user)
	if not ids:
		return "1=0"
	values = ", ".join(frappe.db.escape(i) for i in ids)
	return f"`tab{doctype}`.`{field}` in ({values})"


def member_query(user=None):
	return _condition(user, "Library Member", "name")


def loan_query(user=None):
	return _condition(user, "Book Loan", "member")


def fine_query(user=None):
	return _condition(user, "Library Fine", "member")


def payment_query(user=None):
	return _condition(user, "Fine Payment", "member")


def renewal_query(user=None):
	return _condition(user, "Renewal Request", "member")


def membership_renewal_query(user=None):
	return _condition(user, "Membership Renewal", "member")


def reservation_query(user=None):
	return _condition(user, "Book Reservation", "member")


def has_member_permission(doc, ptype=None, user=None):
	user = user or frappe.session.user
	if not _member_only(user):
		return True
	owner_id = doc.name if doc.doctype == "Library Member" else doc.get("member")
	return owner_id in _my_ids(user)


def has_app_permission():
	"""Show the BTMHSS Library tile on the Apps screen to library staff only."""
	return bool(STAFF & set(frappe.get_roles(frappe.session.user)))
