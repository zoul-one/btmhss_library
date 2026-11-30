"""Email notifications for the eight SRS events.

Each template has a channel-neutral body so SMS / WhatsApp senders can be added
later by implementing another `send_<channel>` function.
"""

import frappe
from frappe.utils import cint, formatdate

from btmhss_library.utils import get_settings

FOOTER = "<p>Thank you for being a member of {{ library_name }}.</p>"

TEMPLATES = {
	"registration": (
		"{{ library_name }} - Welcome, your membership ID is {{ member.name }}",
		"""<p>Dear {{ member.full_name }},</p>
<p>Your library membership has been registered.</p>
<p>Membership ID: <b>{{ member.name }}</b><br>Category: {{ member.member_category }}
{% if member.valid_until %}<br>Valid until: {{ fmt(member.valid_until) }}{% endif %}</p>""",
	),
	"issue": (
		"{{ library_name }} - Book issued: {{ doc.book_title }}",
		"""<p>Dear {{ member.full_name }},</p>
<p>The following book has been issued to you.</p>
<p>Book: {{ doc.book_title }}<br>Issue Date: {{ fmt(doc.issue_date) }}<br>
Due Date: <b>{{ fmt(doc.due_date) }}</b></p>""",
	),
	"return": (
		"{{ library_name }} - Book returned: {{ doc.book_title }}",
		"""<p>Dear {{ member.full_name }},</p>
<p>We have received <b>{{ doc.book_title }}</b> on {{ fmt(doc.return_date) }}.</p>
{% if doc.fine_amount %}<p>An overdue fine of Rs. {{ doc.fine_amount }} applies to this book.</p>{% endif %}""",
	),
	"due_reminder": (
		"{{ library_name }} - Book Return Reminder",
		"""<p>Dear {{ member.full_name }},</p>
<p>This is a friendly reminder that the following book borrowed from {{ library_name }}
is due for return tomorrow.</p>
<p>Book: {{ doc.book_title }}<br>Issue Date: {{ fmt(doc.issue_date) }}<br>
Due Date: {{ fmt(doc.due_date) }}</p>
<p>Please return the book on or before the due date to avoid overdue charges.</p>""",
	),
	"overdue": (
		"{{ library_name }} - Overdue book: {{ doc.book_title }}",
		"""<p>Dear {{ member.full_name }},</p>
<p><b>{{ doc.book_title }}</b> was due on {{ fmt(doc.due_date) }} and is now overdue.
A fine of Rs. {{ settings.fine_per_day }} per day is being added until it is returned.</p>""",
	),
	"fine": (
		"{{ library_name }} - Fine of Rs. {{ doc.amount }} generated",
		"""<p>Dear {{ member.full_name }},</p>
<p>A fine of <b>Rs. {{ doc.amount }}</b> has been recorded for
{{ doc.book_title }} ({{ doc.overdue_days }} overdue days).
Please pay it at the library desk.</p>""",
	),
	"renewal_reminder": (
		"{{ library_name }} - Your membership is due for renewal",
		"""<p>Dear {{ member.full_name }},</p>
<p>Your membership {{ member.name }} is valid until <b>{{ fmt(member.valid_until) }}</b>.
Please renew it at the library to keep borrowing books.</p>""",
	),
	"expiry": (
		"{{ library_name }} - Your membership has expired",
		"""<p>Dear {{ member.full_name }},</p>
<p>Your membership {{ member.name }} expired on {{ fmt(member.valid_until) }}.
Your borrowing history is kept; renew at the library to borrow again.</p>""",
	),
	"renewal_decision": (
		"{{ library_name }} - Renewal request {{ doc.status|lower }}",
		"""<p>Dear {{ member.full_name }},</p>
<p>Your renewal request for <b>{{ doc.book_title }}</b> was {{ doc.status|lower }}.
{% if doc.status == 'Approved' %}New due date: <b>{{ fmt(doc.new_due_date) }}</b>.{% endif %}
{% if doc.decision_note %}<br>Note: {{ doc.decision_note }}{% endif %}</p>""",
	),
}


def notify(event, doc):
	"""Send one notification. Never raises: a mail problem must not block the desk."""
	try:
		settings = get_settings()
		if not cint(settings.enable_email_notifications) or event not in TEMPLATES:
			return False
		member_name = doc.name if doc.doctype == "Library Member" else doc.member
		member = frappe.get_doc("Library Member", member_name)
		if not member.email:
			return False
		context = {
			"doc": doc,
			"member": member,
			"settings": settings,
			"library_name": settings.library_name or "BTMHSS Library",
			"fmt": lambda d: formatdate(d, "dd-MM-yyyy"),
		}
		subject_tpl, body_tpl = TEMPLATES[event]
		frappe.sendmail(
			recipients=[member.email],
			subject=frappe.render_template(subject_tpl, context),
			message=frappe.render_template(body_tpl + FOOTER, context),
			reply_to=settings.library_email or None,
			reference_doctype=doc.doctype,
			reference_name=doc.name,
		)
		return True
	except Exception:
		frappe.log_error(
			title=f"Library notification failed: {event}",
			reference_doctype=doc.doctype,
			reference_name=doc.name,
		)
		return False
