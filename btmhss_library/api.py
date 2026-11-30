"""Whitelisted methods used by the Library Desk page, member portal and dashboard."""

import frappe
from frappe import _
from frappe.utils import add_days, cint, flt, today

from btmhss_library.utils import (
	NON_STUDENT,
	STAFF_ROLES,
	get_borrow_block_reason,
	get_max_books,
	get_member_ids,
	get_outstanding_fines,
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
def search_catalogue(query=None, category=None, limit=20):
	limit = min(cint(limit) or 20, 50)
	filters = {"category": category} if category else {}
	or_filters = None
	if query:
		query = query.strip()[:100]
		copy_book = frappe.db.get_value("Book Copy", query, "book")
		if copy_book:
			filters["name"] = copy_book
		else:
			like = f"%{query}%"
			or_filters = {
				"title": ["like", like],
				"author": ["like", like],
				"isbn": ["like", like.replace("-", "")],
			}
	return frappe.get_all(
		"Library Book",
		filters=filters,
		or_filters=or_filters,
		limit_page_length=limit,
		fields=[
			"name",
			"title",
			"author",
			"category",
			"language",
			"cover_image",
			"total_copies",
			"available_copies",
		],
		order_by="title asc",
		ignore_permissions=True,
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
