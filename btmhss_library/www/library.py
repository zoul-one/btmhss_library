from urllib.parse import quote

import frappe
from frappe.sessions import get_csrf_token

from btmhss_library.api import get_session_info

no_cache = 1


def get_context(context):
	"""Serves the Vue app built from /frontend at /library and /library/*."""
	# The membership application form is public; everything else needs a login.
	public = frappe.request.path.rstrip("/") in ("/library/apply",)
	if frappe.session.user == "Guest" and not public:
		frappe.local.flags.redirect_location = "/login?redirect-to=" + quote(frappe.request.path)
		raise frappe.Redirect

	csrf_token = ""
	if frappe.session.user != "Guest":
		csrf_token = get_csrf_token()
		frappe.db.commit()  # the token is stored in the session; keep it before the page renders
	context.no_cache = 1
	context.boot = {
		"csrf_token": csrf_token,
		"site_name": frappe.local.site,
		"library_session": get_session_info(),
	}
	return context
