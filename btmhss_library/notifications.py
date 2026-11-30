"""Email notifications for the eight SRS events.

Each template has a channel-neutral body so SMS / WhatsApp senders can be added
later by implementing another `send_<channel>` function.
"""

import frappe
from frappe.utils import cint, formatdate

from btmhss_library.utils import get_renewal_fee, get_settings

CREDIT_HTML = (
	'<p style="margin-top:28px;padding-top:12px;border-top:1px solid #e5e7eb;font-size:11px;color:#9ca3af">'
	"&copy; BTMHSS Thurayur</p>"
)
FOOTER = "<p>Thank you for being a member of {{ library_name }}.</p>" + CREDIT_HTML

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
Please renew it at the library to keep borrowing books.</p>
{% if renewal_fee %}<p>Renewal fee for {{ member.member_category }} members: <b>Rs. {{ renewal_fee }}</b>, payable at the library desk.</p>{% endif %}""",
	),
	"expiry": (
		"{{ library_name }} - Your membership has expired",
		"""<p>Dear {{ member.full_name }},</p>
<p>Your membership {{ member.name }} expired on {{ fmt(member.valid_until) }}.
Your borrowing history is kept; renew at the library to borrow again.</p>
{% if renewal_fee %}<p>Renewal fee: <b>Rs. {{ renewal_fee }}</b>.</p>{% endif %}""",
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
			"renewal_fee": get_renewal_fee(member.member_category, settings),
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


# ------------------------------------------------------------------ membership applications
def _library_name():
	return frappe.db.get_single_value("Library Settings", "library_name") or "BTMHSS Library"


def _reply_to():
	return frappe.db.get_single_value("Library Settings", "library_email") or None


def membership_card_html(member):
	"""The card as email-safe HTML (tables and inline styles only)."""
	from frappe.utils import get_url

	banner = get_url("/assets/btmhss_library/images/vangmayam_banner.jpg")
	valid = (
		f"Valid until {formatdate(member.valid_until, 'dd MMM yyyy')}"
		if member.valid_until
		else "Valid while studying at BTMHSS"
	)
	return f"""
<table role="presentation" cellpadding="0" cellspacing="0" width="100%" style="max-width:460px;border-collapse:separate;
  border-radius:16px;overflow:hidden;background:#0f5e56;background-image:linear-gradient(135deg,#0b4a44,#0f5e56 45%,#168a7d);
  color:#ffffff;font-family:Inter,Segoe UI,Arial,sans-serif">
  <tr><td style="padding:0"><img src="{banner}" alt="{_library_name()}" width="460"
      style="display:block;width:100%;max-width:460px;height:auto;border:0"></td></tr>
  <tr><td style="padding:18px 22px 4px 22px;font-size:11px;letter-spacing:1.5px;text-transform:uppercase;color:#b9ddd7">
      Membership ID</td></tr>
  <tr><td style="padding:0 22px;font-family:Menlo,Consolas,monospace;font-size:28px;font-weight:700;letter-spacing:1px">
      {frappe.utils.escape_html(member.name)}</td></tr>
  <tr><td style="padding:14px 22px 20px 22px">
    <div style="font-size:17px;font-weight:600">{frappe.utils.escape_html(member.full_name)}</div>
    <div style="font-size:13px;color:#d4ece8">{member.member_category} member &middot; {valid}</div>
  </td></tr>
</table>"""


def _attach_card_pdf(member):
	try:
		return [
			frappe.attach_print(
				"Library Member",
				member.name,
				file_name=f"Membership Card {member.name.replace('/', '-')}",
				print_format="Membership Card",
				print_letterhead=False,
			)
		]
	except Exception:
		frappe.log_error(
			title="Membership card PDF failed", reference_doctype="Library Member", reference_name=member.name
		)
		return []


def email_welcome_pack(member, user, reset_link=None):
	"""Welcome email: digital card (inline + PDF), portal URL and login details."""
	from frappe.utils import get_url

	portal = get_url("/library")
	card_page = get_url("/library/card")
	if reset_link:
		access = f"""
<p style="margin:0 0 6px 0"><b>Username:</b> {frappe.utils.escape_html(user)}</p>
<p style="margin:0 0 14px 0">Set your password with this one-time link, then sign in:</p>
<p style="margin:0 0 18px 0"><a href="{reset_link}" style="background:#0f5e56;color:#fff;padding:10px 18px;border-radius:8px;
  text-decoration:none;font-weight:600;display:inline-block">Set my password</a></p>
<p style="margin:0;font-size:12px;color:#6b7280">If the link has expired, use <a href="{get_url("/login#forgot")}">Forgot password</a>
 on the login page with the same email.</p>"""
	else:
		access = f"""
<p style="margin:0 0 6px 0"><b>Username:</b> {frappe.utils.escape_html(user)}</p>
<p style="margin:0">You already have a login. Sign in with your existing password.</p>"""

	message = f"""
<div style="font-family:Inter,Segoe UI,Arial,sans-serif;color:#1f2937;font-size:14px;line-height:1.55">
<p>Dear {frappe.utils.escape_html(member.full_name)},</p>
<p>Welcome to {_library_name()}! Your membership is active. Here is your digital membership card.
Show it (or the attached PDF) at the library desk when you borrow books.</p>
{membership_card_html(member)}
<h3 style="margin:24px 0 8px 0;font-size:16px">Your library account</h3>
<p style="margin:0 0 6px 0"><b>Portal:</b> <a href="{portal}">{portal}</a></p>
{access}
<p style="margin:18px 0 0 0">In the portal you can see your books and due dates, request renewals, check fines,
search the catalogue and open your card any time at <a href="{card_page}">{card_page}</a>.</p>
<p style="margin:18px 0 0 0;font-size:13px;color:#4b5563">Rules: up to 2 books at a time, 14 days per loan,
₹5 per book per day after the due date.</p>
<p>Happy reading!<br>{_library_name()}</p>
{CREDIT_HTML}
</div>"""
	frappe.sendmail(
		recipients=[member.email],
		subject=f"Welcome to {_library_name()} - your membership ID is {member.name}",
		message=message,
		attachments=_attach_card_pdf(member),
		reply_to=_reply_to(),
		reference_doctype="Library Member",
		reference_name=member.name,
		now=False,
	)


def send_application_received(application):
	try:
		frappe.sendmail(
			recipients=[application.email],
			subject=f"{_library_name()} - we received your membership application",
			message=f"""<p>Dear {frappe.utils.escape_html(application.full_name)},</p>
<p>Thank you for applying for {application.applicant_category} membership. Your reference number is
<b>{application.name}</b>. The librarian will review it and you will get an email with your membership card
and login details once it is approved.</p><p>{_library_name()}</p>{CREDIT_HTML}""",
			reply_to=_reply_to(),
			reference_doctype=application.doctype,
			reference_name=application.name,
		)
		staff = _library_staff_emails()
		if staff:
			from frappe.utils import get_url

			frappe.sendmail(
				recipients=staff,
				subject=f"New membership application: {application.full_name} ({application.applicant_category})",
				message=f"""<p>{frappe.utils.escape_html(application.full_name)} applied for {application.applicant_category} membership.</p>
<p><a href="{get_url("/app/membership-application/" + application.name)}">Review application {application.name}</a></p>""",
				reference_doctype=application.doctype,
				reference_name=application.name,
			)
	except Exception:
		frappe.log_error(
			title="Application email failed",
			reference_doctype=application.doctype,
			reference_name=application.name,
		)


def send_application_rejected(application):
	try:
		frappe.sendmail(
			recipients=[application.email],
			subject=f"{_library_name()} - about your membership application {application.name}",
			message=f"""<p>Dear {frappe.utils.escape_html(application.full_name)},</p>
<p>We are sorry, we could not approve your membership application.</p>
<p><b>Reason:</b> {frappe.utils.escape_html(application.rejection_reason or "")}</p>
<p>Please contact the library if you have questions.</p><p>{_library_name()}</p>{CREDIT_HTML}""",
			reply_to=_reply_to(),
			reference_doctype=application.doctype,
			reference_name=application.name,
		)
	except Exception:
		frappe.log_error(
			title="Application email failed",
			reference_doctype=application.doctype,
			reference_name=application.name,
		)


def _library_staff_emails():
	users = frappe.get_all(
		"Has Role",
		filters={"role": ["in", ["Librarian", "Library Administrator"]], "parenttype": "User"},
		pluck="parent",
		distinct=True,
	)
	return [
		u for u in users if u not in ("Administrator", "Guest") and frappe.db.get_value("User", u, "enabled")
	]
