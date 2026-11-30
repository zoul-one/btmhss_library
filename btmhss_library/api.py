"""Whitelisted methods used by the Library Desk page, member portal and dashboard."""

import frappe
from frappe import _
from frappe.rate_limiter import rate_limit
from frappe.utils import add_days, cint, flt, today

from btmhss_library.utils import (
	NON_STUDENT,
	STAFF_ROLES,
	get_borrow_block_reason,
	get_max_books,
	get_member_ids,
	get_outstanding_fines,
	get_renewal_fee,
	get_session_member,
)

LOAN_FIELDS = [
	"name",
	"book_title",
	"book_copy",
	"issue_date",
	"due_date",
	"return_date",
	"status",
	"fine_amount",
	"renewal_count",
	"member",
]


# ------------------------------------------------------------------ desk
@frappe.whitelist()
def issue_book(member, accession_number):
	frappe.only_for(STAFF_ROLES)
	loan = frappe.get_doc(
		{
			"doctype": "Book Loan",
			"member": member.strip(),
			"book_copy": accession_number.strip(),
		}
	).insert()
	return {
		"loan": loan.name,
		"due_date": loan.due_date,
		"book_title": loan.book_title,
		"member_name": loan.member_name,
	}


@frappe.whitelist()
def return_book(accession_number, return_date=None):
	frappe.only_for(STAFF_ROLES)
	name = frappe.db.get_value("Book Loan", {"book_copy": accession_number.strip(), "status": "Issued"})
	if not name:
		frappe.throw(_("Copy {0} is not on loan.").format(accession_number))
	loan = frappe.get_doc("Book Loan", name)
	result = loan.return_book(return_date)
	result.update(
		{
			"loan": loan.name,
			"book_title": loan.book_title,
			"member": loan.member,
			"member_name": loan.member_name,
		}
	)
	return result


@frappe.whitelist()
def get_member_status(member):
	frappe.only_for(STAFF_ROLES)
	doc = frappe.get_doc("Library Member", member)
	loans = frappe.get_all(
		"Book Loan", filters={"member": member, "status": "Issued"}, fields=LOAN_FIELDS, order_by="due_date"
	)
	return {
		"name": doc.name,
		"full_name": doc.full_name,
		"category": doc.member_category,
		"status": doc.status,
		"valid_until": doc.valid_until,
		"loans": loans,
		"limit": get_max_books(doc),
		"outstanding_fines": get_outstanding_fines(member),
		"block_reason": get_borrow_block_reason(doc),
	}


# ------------------------------------------------------------------ catalogue (public)
@frappe.whitelist(allow_guest=True)
def search_catalogue(query=None, category=None, limit=24, start=0, available_only=0):
	"""Title / author / ISBN / accession search; a category also matches its subcategories."""
	limit = min(cint(limit) or 24, 60)
	conditions, values = [], {"limit": limit, "start": max(cint(start), 0)}
	query = (query or "").strip()[:100]
	if query:
		copy_book = frappe.db.get_value("Book Copy", query, "book")
		if copy_book:
			conditions.append("b.name = %(book)s")
			values["book"] = copy_book
		else:
			conditions.append("(b.title like %(q)s or b.author like %(q)s or b.isbn like %(isbn)s)")
			values.update({"q": f"%{query}%", "isbn": f"%{query.replace('-', '')}%"})
	if category:
		conditions.append("(b.category = %(category)s or b.sub_category = %(category)s)")
		values["category"] = category
	if cint(available_only):
		conditions.append("b.available_copies > 0")
	where = f"where {' and '.join(conditions)}" if conditions else ""
	return frappe.db.sql(
		f"""select b.name, b.title, b.author, b.category, b.sub_category, b.language,
			b.cover_image, b.total_copies, b.available_copies
		from `tabLibrary Book` b {where}
		order by b.title asc limit %(limit)s offset %(start)s""",
		values,
		as_dict=True,
	)


# ------------------------------------------------------------------ portal (member)
def _require_member():
	member = get_session_member()
	if not member:
		frappe.throw(_("Your login is not linked to a library membership."), frappe.PermissionError)
	return member


@frappe.whitelist()
def get_my_library():
	member = _require_member()
	ids = get_member_ids(member)
	doc = frappe.get_doc("Library Member", member)
	return {
		"member": {
			"name": doc.name,
			"full_name": doc.full_name,
			"category": doc.member_category,
			"status": doc.status,
			"joining_date": doc.joining_date,
			"valid_until": doc.valid_until,
			"mobile": doc.mobile,
			"email": doc.email,
			"renewal_fee": get_renewal_fee(doc.member_category),
		},
		"current_loans": frappe.get_all(
			"Book Loan",
			fields=LOAN_FIELDS,
			order_by="due_date",
			filters={"member": ["in", ids], "status": "Issued"},
		),
		"history": frappe.get_all(
			"Book Loan",
			fields=LOAN_FIELDS,
			order_by="issue_date desc",
			filters={"member": ["in", ids], "status": ["!=", "Issued"]},
			limit_page_length=100,
		),
		"fines": frappe.get_all(
			"Library Fine",
			order_by="creation desc",
			filters={"member": ["in", ids], "outstanding_amount": [">", 0]},
			fields=["name", "book_title", "overdue_days", "amount", "outstanding_amount", "status"],
		),
		"pending_renewals": frappe.get_all(
			"Renewal Request", pluck="book_loan", filters={"member": ["in", ids], "status": "Pending"}
		),
		"reservations": frappe.get_all(
			"Book Reservation",
			filters={"member": ["in", ids], "status": "Open"},
			fields=["name", "book", "book_title", "reservation_date"],
		),
		"outstanding_total": get_outstanding_fines(member),
		"recommendations": get_recommendations(ids),
	}


@frappe.whitelist()
def request_renewal(book_loan):
	member = _require_member()
	if frappe.db.get_value("Book Loan", book_loan, "member") not in get_member_ids(member):
		frappe.throw(_("Not permitted"), frappe.PermissionError)
	doc = frappe.get_doc({"doctype": "Renewal Request", "book_loan": book_loan, "requested_via": "Portal"})
	doc.insert(ignore_permissions=True)
	return doc.name


@frappe.whitelist()
def update_my_profile(**kwargs):
	"""Members may edit only these fields (SRS 7.11)."""
	allowed = (
		"mobile",
		"email",
		"address",
		"occupation",
		"educational_qualification",
		"academic_interests",
		"professional_interests",
		"favourite_authors",
		"reading_habits",
		"other_interests",
	)
	doc = frappe.get_doc("Library Member", _require_member())
	doc.update({k: v for k, v in kwargs.items() if k in allowed})
	doc.flags.ignore_permissions = True
	doc.save()
	return "ok"


def get_recommendations(member_ids, limit=6):
	"""Books in preferred categories or by favourite authors, not yet borrowed, popular first."""
	doc = frappe.get_doc("Library Member", member_ids[0])
	cats = [r.book_category for r in doc.preferred_categories] or ["__none__"]
	authors = [a.strip() for a in (doc.favourite_authors or "").split(",") if a.strip()] or ["__none__"]
	has_prefs = cats != ["__none__"] or authors != ["__none__"]
	borrowed = set(frappe.get_all("Book Loan", filters={"member": ["in", member_ids]}, pluck="book"))
	where = (
		"where (b.category in %(cats)s or b.sub_category in %(cats)s or b.author in %(authors)s)"
		if has_prefs
		else ""
	)
	rows = frappe.db.sql(
		f"""
        select b.name, b.title, b.author, b.category, b.available_copies, count(l.name) as loans
        from `tabLibrary Book` b left join `tabBook Loan` l on l.book = b.name
        {where}
        group by b.name order by loans desc, b.title limit 50""",
		{"cats": cats, "authors": authors},
		as_dict=True,
	)
	return [r for r in rows if r.name not in borrowed][:limit]


# ------------------------------------------------------------------ dashboard
@frappe.whitelist()
def get_dashboard_stats():
	frappe.only_for((*STAFF_ROLES, "Library Management"))
	t = today()
	count = frappe.db.count
	by_category = frappe.db.sql("""select member_category, count(*) from `tabLibrary Member`
        where status != 'Converted' group by member_category""")
	return {
		"total_members": count("Library Member", {"status": ["!=", "Converted"]}),
		"active_members": count("Library Member", {"status": "Active"}),
		"expired_members": count("Library Member", {"status": "Expired"}),
		"members_by_category": dict(by_category),
		"total_titles": count("Library Book"),
		"total_copies": count("Book Copy", {"status": ["!=", "Withdrawn"]}),
		"available_copies": count("Book Copy", {"status": "Available"}),
		"issued_copies": count("Book Copy", {"status": "Issued"}),
		"overdue_loans": count("Book Loan", {"status": "Issued", "due_date": ["<", t]}),
		"due_today": count("Book Loan", {"status": "Issued", "due_date": t}),
		"outstanding_fines": flt(
			frappe.db.sql("select coalesce(sum(outstanding_amount),0) from `tabLibrary Fine`")[0][0]
		),
		"renewals_due_7_days": count(
			"Library Member",
			{
				"member_category": ["in", NON_STUDENT],
				"status": "Active",
				"valid_until": ["between", [t, add_days(t, 7)]],
			},
		),
		"pending_renewal_requests": count("Renewal Request", {"status": "Pending"}),
		"recent_transactions": frappe.get_all(
			"Book Loan",
			fields=["name", "member_name", "book_title", "status", "modified"],
			order_by="modified desc",
			limit_page_length=10,
		),
	}


# ------------------------------------------------------------------ Vue app (/library)
PROFILE_FIELDS = (
	"mobile",
	"email",
	"address",
	"occupation",
	"educational_qualification",
	"academic_interests",
	"professional_interests",
	"favourite_authors",
	"reading_habits",
	"other_interests",
)


@frappe.whitelist(allow_guest=True)
def get_session_info():
	"""Who is using the Vue app, and which areas they may open."""
	user = frappe.session.user
	roles = set(frappe.get_roles(user))
	member = get_session_member(user)
	details = (
		frappe.db.get_value(
			"Library Member", member, ["full_name", "member_category", "status"], as_dict=True
		)
		if member
		else None
	)
	return {
		"user": user,
		"full_name": (details and details.full_name) or frappe.utils.get_fullname(user),
		"user_image": frappe.db.get_value("User", user, "user_image"),
		"member": member,
		"member_category": details and details.member_category,
		"member_status": details and details.status,
		"can_issue": bool(roles & set(STAFF_ROLES)),
		"can_view_dashboard": bool(roles & {*STAFF_ROLES, "Library Management"}),
		"has_desk_access": user != "Guest"
		and frappe.db.get_value("User", user, "user_type") == "System User",
		"is_guest": user == "Guest",
		"library_name": frappe.db.get_single_value("Library Settings", "library_name") or "BTMHSS Library",
	}


@frappe.whitelist(allow_guest=True)
def get_categories():
	return frappe.get_all(
		"Book Category",
		fields=["name", "parent_category"],
		order_by="name asc",
		ignore_permissions=True,
	)


@frappe.whitelist()
def get_book(name):
	book = frappe.db.get_value(
		"Library Book",
		name,
		[
			"name",
			"title",
			"author",
			"co_author",
			"isbn",
			"publisher",
			"edition",
			"publication_year",
			"language",
			"category",
			"sub_category",
			"pages",
			"description",
			"cover_image",
			"total_copies",
			"available_copies",
		],
		as_dict=True,
	)
	if not book:
		frappe.throw(_("Book not found."), frappe.DoesNotExistError)
	member = get_session_member()
	ids = get_member_ids(member) if member else []
	book.times_borrowed = frappe.db.count("Book Loan", {"book": name})
	book.my_reservation = (
		frappe.db.get_value("Book Reservation", {"book": name, "member": ["in", ids], "status": "Open"})
		if ids
		else None
	)
	book.on_loan_to_me = (
		bool(frappe.db.exists("Book Loan", {"book": name, "member": ["in", ids], "status": "Issued"}))
		if ids
		else False
	)
	book.shelf = frappe.db.get_value(
		"Book Copy", {"book": name, "status": "Available"}, ["shelf_number", "rack_number"], as_dict=True
	)
	return book


@frappe.whitelist()
def reserve_book(book):
	member = _require_member()
	if cint(frappe.db.get_value("Library Book", book, "available_copies")) > 0:
		frappe.throw(_("A copy is on the shelf now. Please collect it at the library desk."))
	doc = frappe.get_doc({"doctype": "Book Reservation", "book": book, "member": member})
	doc.insert(ignore_permissions=True)
	return doc.name


@frappe.whitelist()
def cancel_reservation(name):
	member = _require_member()
	doc = frappe.get_doc("Book Reservation", name)
	if doc.member not in get_member_ids(member):
		frappe.throw(_("Not permitted"), frappe.PermissionError)
	doc.status = "Cancelled"
	doc.save(ignore_permissions=True)
	return "ok"


@frappe.whitelist()
def get_my_profile():
	doc = frappe.get_doc("Library Member", _require_member())
	data = {f: doc.get(f) for f in PROFILE_FIELDS}
	data.update(
		{
			"name": doc.name,
			"full_name": doc.full_name,
			"member_category": doc.member_category,
			"joining_date": doc.joining_date,
			"valid_until": doc.valid_until,
			"status": doc.status,
			"preferred_categories": [r.book_category for r in doc.preferred_categories],
		}
	)
	return data


@frappe.whitelist()
def save_my_profile(profile):
	"""Members may edit only their contact and reading-profile fields (SRS 7.11)."""
	profile = frappe.parse_json(profile)
	doc = frappe.get_doc("Library Member", _require_member())
	doc.update({k: profile.get(k) for k in PROFILE_FIELDS if k in profile})
	if "preferred_categories" in profile:
		doc.set("preferred_categories", [])
		for category in profile.get("preferred_categories") or []:
			if frappe.db.exists("Book Category", category):
				doc.append("preferred_categories", {"book_category": category})
	doc.flags.ignore_permissions = True
	doc.save()
	return get_my_profile()


@frappe.whitelist()
def get_dashboard_charts():
	frappe.only_for((*STAFF_ROLES, "Library Management"))
	since = add_days(today(), -365)
	monthly = frappe.db.sql(
		"""select date_format(issue_date, '%%Y-%%m') as month, member_category, count(*) as loans
		from `tabBook Loan` where issue_date >= %s
		group by month, member_category order by month""",
		since,
		as_dict=True,
	)
	top_categories = frappe.db.sql(
		"""select b.category, count(*) as loans
		from `tabBook Loan` l join `tabLibrary Book` b on b.name = l.book
		where l.issue_date >= %s group by b.category order by loans desc limit 8""",
		since,
		as_dict=True,
	)
	members = frappe.db.sql(
		"""select member_category as category, count(*) as members from `tabLibrary Member`
		where status = 'Active' group by member_category""",
		as_dict=True,
	)
	return {"monthly": monthly, "top_categories": top_categories, "members": members}


@frappe.whitelist()
def get_my_fines():
	ids = get_member_ids(_require_member())
	fines = frappe.get_all(
		"Library Fine",
		filters={"member": ["in", ids]},
		fields=[
			"name",
			"book_title",
			"overdue_days",
			"amount",
			"paid_amount",
			"waived_amount",
			"outstanding_amount",
			"status",
			"creation",
		],
		order_by="creation desc",
		ignore_permissions=True,
	)
	payments = frappe.get_all(
		"Fine Payment",
		filters={"member": ["in", ids]},
		fields=["name", "library_fine", "amount", "payment_date", "mode_of_payment"],
		order_by="payment_date desc",
		ignore_permissions=True,
	)
	return {
		"fines": fines,
		"payments": payments,
		"outstanding_total": sum(flt(f.outstanding_amount) for f in fines),
		"fine_per_day": flt(frappe.db.get_single_value("Library Settings", "fine_per_day")),
	}


# ------------------------------------------------------------------ membership application (public)
APPLICATION_FIELDS = (
	"applicant_category",
	"full_name",
	"date_of_birth",
	"mobile",
	"email",
	"address",
	"admission_number",
	"admission_year",
	"child_name",
	"child_admission_number",
	"child_admission_year",
	"designation",
	"department",
	"teacher_joining_date",
	"occupation",
	"educational_qualification",
	"academic_interests",
	"favourite_authors",
	"reading_habits",
	"declaration",
)


@frappe.whitelist(allow_guest=True, methods=["POST"])
@rate_limit(limit=5, seconds=60 * 60)
def submit_membership_application(application):
	"""Public form: anyone can apply; staff approve it in the desk."""
	data = frappe.parse_json(application) or {}
	doc = frappe.new_doc("Membership Application")
	doc.update({k: data.get(k) for k in APPLICATION_FIELDS if data.get(k) not in (None, "")})
	doc.status = "Pending"
	for category in data.get("preferred_categories") or []:
		if frappe.db.exists("Book Category", category):
			doc.append("preferred_categories", {"book_category": category})
	doc.flags.ignore_permissions = True
	doc.insert()
	return {"name": doc.name, "email": doc.email}


@frappe.whitelist()
def get_my_card():
	from frappe.utils import get_url

	from btmhss_library.utils import membership_qr_svg

	doc = frappe.get_doc("Library Member", _require_member())
	return {
		"name": doc.name,
		"full_name": doc.full_name,
		"category": doc.member_category,
		"status": doc.status,
		"valid_until": doc.valid_until,
		"joining_date": doc.joining_date,
		"qr": membership_qr_svg(doc.name, scale=6),
		"pdf_url": get_url(
			"/api/method/frappe.utils.print_format.download_pdf?"
			+ frappe.utils.urlencode(
				{
					"doctype": "Library Member",
					"name": doc.name,
					"format": "Membership Card",
					"no_letterhead": 1,
				}
			)
		),
	}
