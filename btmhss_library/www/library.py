from urllib.parse import quote

import frappe
from frappe.sessions import get_csrf_token

from btmhss_library.api import get_session_info

no_cache = 1


def get_context(context):
	"""Serves the Vue app built from /frontend at /library and /library/*."""
	if frappe.session.user == "Guest":
		frappe.local.flags.redirect_location = "/login?redirect-to=" + quote(frappe.request.path)
		raise frappe.Redirect

	csrf_token = get_csrf_token()
	frappe.db.commit()  # the token is stored in the session; keep it before the page renders
	context.no_cache = 1
	context.boot = {
		"csrf_token": csrf_token,
		"site_name": frappe.local.site,
		"library_session": get_session_info(),
	}
	return context
