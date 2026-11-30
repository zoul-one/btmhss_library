import frappe
from frappe import _

no_cache = 1


def get_context(context):
	if frappe.session.user == "Guest":
		frappe.local.flags.redirect_location = "/login?redirect-to=/library"
		raise frappe.Redirect
	from btmhss_library.api import get_my_library
	from btmhss_library.utils import get_session_member

	context.no_breadcrumbs = 1
	context.title = _("My Library")
	context.data = get_my_library() if get_session_member() else None
	context.categories = frappe.get_all("Book Category", pluck="name", order_by="name")
