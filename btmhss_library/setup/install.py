import frappe

ROLES = {
	"Library Administrator": 1,
	"Librarian": 1,
	"Library Management": 1,
	"Library Member": 0,  # portal only, no desk access
}

CATEGORIES = [
	"Fiction",
	"Non-fiction",
	"Literature",
	"History",
	"Science",
	"Mathematics",
	"Technology",
	"Philosophy",
	"Religion",
	"Biography",
	"Autobiography",
	"Business and Management",
	"Self-development",
	"Competitive Examinations",
	"Children's Literature",
	"Malayalam Literature",
	"English Literature",
	"Other Indian and Foreign Languages",
]

DEFAULT_SETTINGS = {
	"max_books": 2,
	"max_books_teacher": 2,
	"loan_days": 14,
	"reminder_day": 13,
	"fine_per_day": 5,
	"block_borrowing_fine_above": 0,
	"max_renewals": 1,
	"renewal_period_from": "Previous Due Date",
	"allow_overdue_renewal": 0,
	"membership_validity_days": 365,
	"renewal_alert_day": 364,
	"reset_sequence_yearly": 0,
	"enable_email_notifications": 1,
	"library_name": "BTMHSS Library",
}


def after_install():
	ensure_roles()
	for name in CATEGORIES:
		if not frappe.db.exists("Book Category", name):
			frappe.get_doc({"doctype": "Book Category", "category_name": name}).insert(
				ignore_permissions=True
			)
	settings = frappe.get_doc("Library Settings")
	settings.update(DEFAULT_SETTINGS)
	settings.save(ignore_permissions=True)
	frappe.db.commit()


def ensure_roles():
	for role, desk in ROLES.items():
		if not frappe.db.exists("Role", role):
			frappe.get_doc({"doctype": "Role", "role_name": role, "desk_access": desk}).insert(
				ignore_permissions=True
			)
