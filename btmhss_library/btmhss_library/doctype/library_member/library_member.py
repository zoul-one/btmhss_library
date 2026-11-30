# Copyright (c) 2026, Zoul Technologies Pvt Ltd and contributors
# For license information, please see license.txt

import re

import frappe
from frappe import _
from frappe.model.document import Document
from frappe.model.naming import getseries
from frappe.utils import cint, getdate, today

from btmhss_library.notifications import email_welcome_pack, notify
from btmhss_library.utils import ADMIN_ROLES, NON_STUDENT, STAFF_ROLES, compute_valid_until, get_settings

PROFILE_FIELDS = (
	"full_name",
	"admission_number",
	"admission_year",
	"mobile",
	"email",
	"address",
	"date_of_birth",
	"occupation",
	"educational_qualification",
	"academic_interests",
	"professional_interests",
	"favourite_authors",
	"reading_habits",
	"other_interests",
)


class LibraryMember(Document):
	# ------------------------------------------------------------ naming (SRS 2.2)
	def autoname(self):
		self.membership_id = self.generate_membership_id()
		if frappe.db.exists("Library Member", self.membership_id):
			frappe.throw(
				_("Membership ID {0} already exists.").format(self.membership_id), frappe.DuplicateEntryError
			)
		self.name = self.membership_id

	def generate_membership_id(self):
		category = self.member_category
		if category in ("Student", "Alumni"):
			self.validate_admission_fields()
			base = f"{self.admission_number}/{self.admission_year}"
			return base if category == "Student" else f"A{base}"

		if category in ("Teacher", "General Public"):
			prefix = "T" if category == "Teacher" else "G"
			year = getdate(self.joining_date or today()).year
			key = f"LIB-{prefix}-{year}-" if cint(get_settings().reset_sequence_yearly) else f"LIB-{prefix}-"
			# getseries locks the counter row, so two librarians never get the same number
			return f"{prefix}{getseries(key, 3)}/{year}"

		if category == "Parent":
			child = self.get_first_child()
			adm, year = frappe.db.get_value("Library Member", child, ["admission_number", "admission_year"])
			base = f"P{adm}/{year}"
			candidate, n = base, 1
			while frappe.db.exists("Library Member", candidate):  # second parent: P125/2026-2
				n += 1
				candidate = f"{base}-{n}"
			return candidate

		frappe.throw(_("Please select a member category."))

	def get_first_child(self):
		if not self.children:
			frappe.throw(_("Add at least one child studying at BTMHSS."))
		return self.children[0].student

	def validate_admission_fields(self):
		self.admission_number = (self.admission_number or "").strip()
		self.admission_year = (self.admission_year or "").strip()
		if not self.admission_number or not re.fullmatch(r"\d{4}", self.admission_year):
			frappe.throw(_("Admission number and a four-digit admission year are required."))

	# ------------------------------------------------------------ validation
	def validate(self):
		self.joining_date = self.joining_date or today()
		self.normalise_contact()
		if self.is_new():
			self.check_duplicates()
		if self.member_category == "Parent":
			self.validate_children()
		if self.member_category in NON_STUDENT and not self.valid_until:
			self.valid_until = compute_valid_until(self.joining_date, get_settings().membership_validity_days)
		if self.member_category == "Student":
			self.valid_until = None
			if self.academic_status in ("Completed", "Exited") and self.status == "Active":
				self.status = "Expired"

	def normalise_contact(self):
		if self.mobile:
			digits = re.sub(r"\D", "", self.mobile)
			if len(digits) == 12 and digits.startswith("91"):
				digits = digits[2:]
			if len(digits) != 10:
				frappe.throw(_("Mobile number must have 10 digits."))
			self.mobile = digits
		if self.email:
			self.email = self.email.strip().lower()

	def check_duplicates(self):
		"""SRS: prevent duplicate registrations (students share family phones, so skip them)."""
		if self.member_category == "Student":
			return
		for field in ("mobile", "email"):
			value = self.get(field)
			if not value:
				continue
			existing = frappe.db.get_value(
				"Library Member",
				{
					field: value,
					"member_category": self.member_category,
					"status": ["!=", "Converted"],
					"name": ["!=", self.name or ""],
				},
			)
			if existing:
				frappe.throw(
					_("A {0} member with this {1} already exists: {2}").format(
						self.member_category, self.meta.get_label(field), existing
					)
				)

	def validate_children(self):
		for row in self.children:
			if frappe.db.get_value("Library Member", row.student, "member_category") != "Student":
				frappe.throw(_("Row {0}: {1} is not a student member.").format(row.idx, row.student))

	def after_insert(self):
		if not self.flags.skip_registration_email:
			notify("registration", self)

	# ------------------------------------------------------------ actions
	@frappe.whitelist()
	def mark_course_completed(self, academic_status="Completed"):
		frappe.only_for(STAFF_ROLES)
		if self.member_category != "Student":
			frappe.throw(_("Only student memberships follow academic status."))
		self.academic_status = academic_status
		self.save()

	@frappe.whitelist()
	def convert_to_alumni(self):
		"""SRS 2.4: new A-prefixed membership; the student record and its history stay."""
		frappe.only_for(STAFF_ROLES)
		if self.member_category != "Student" or self.converted_to:
			frappe.throw(_("Only an unconverted student can become an alumni member."))
		if frappe.db.count("Book Loan", {"member": self.name, "status": "Issued"}):
			frappe.throw(_("Please collect all issued books before conversion."))

		alumni = frappe.new_doc("Library Member")
		alumni.update({f: self.get(f) for f in PROFILE_FIELDS})
		alumni.update({"member_category": "Alumni", "joining_date": today(), "converted_from": self.name})
		for row in self.preferred_categories:
			alumni.append("preferred_categories", {"book_category": row.book_category})
		alumni.insert()

		if self.academic_status == "Studying":
			self.db_set("academic_status", "Completed")
		self.db_set({"status": "Converted", "converted_to": alumni.name})
		if self.user:
			user = self.user
			self.db_set("user", None)
			alumni.db_set("user", user)
		return alumni.name

	@frappe.whitelist()
	def renew_membership(self, fee=None, receipt_number=None, fee_waived=0, mode_of_payment="Cash"):
		"""Renew for another period. An empty fee is filled from Library Settings for this category."""
		frappe.only_for(STAFF_ROLES)
		renewal = frappe.get_doc(
			{
				"doctype": "Membership Renewal",
				"member": self.name,
				"fee": fee,
				"fee_waived": cint(fee_waived),
				"mode_of_payment": mode_of_payment,
				"receipt_number": receipt_number,
			}
		).insert()
		return renewal.new_valid_until

	@frappe.whitelist()
	def set_suspension(self, suspend, reason=None):
		frappe.only_for((*ADMIN_ROLES, "Librarian"))
		if cint(suspend):
			if not reason:
				frappe.throw(_("Please give a reason for suspension."))
			self.status, self.suspension_reason = "Suspended", reason
		else:
			expired = self.valid_until and getdate(self.valid_until) < getdate(today())
			self.status = "Expired" if expired else "Active"
		self.save()

	@frappe.whitelist()
	def create_portal_user(self):
		"""Create (or link) the login and send the welcome pack with card and set-password link."""
		return self.send_welcome_pack()

	def ensure_portal_user(self):
		"""Return (user, created). Never sends Frappe's own welcome email; the welcome pack does that."""
		if not self.email:
			frappe.throw(_("Add an email ID first."))
		user = self.user or frappe.db.get_value("User", {"email": self.email})
		created = False
		if user:
			user_doc = frappe.get_doc("User", user)
			if "Library Member" not in frappe.get_roles(user):
				user_doc.flags.ignore_permissions = True
				user_doc.add_roles("Library Member")
		else:
			user = (
				frappe.get_doc(
					{
						"doctype": "User",
						"email": self.email,
						"first_name": self.full_name,
						"mobile_no": self.mobile,
						"user_type": "Website User",
						"send_welcome_email": 0,
						"roles": [{"role": "Library Member"}],
					}
				)
				.insert(ignore_permissions=True)
				.name
			)
			created = True
		if self.user != user:
			self.db_set("user", user)
		return user, created

	@frappe.whitelist()
	def send_welcome_pack(self):
		"""Email the digital membership card, portal URL and login details.

		A new login gets a set-password link; an existing login is told to use its password.
		"""
		frappe.only_for(STAFF_ROLES)
		if self.status not in ("Active",):
			frappe.throw(_("Only an active membership can receive a membership card."))
		user, created = self.ensure_portal_user()
		reset_link = make_set_password_link(user) if created else None
		email_welcome_pack(self, user, reset_link)
		return user


def make_set_password_link(user):
	"""A one-time link to set the password (Frappe's own reset flow, without its email)."""
	user_doc = frappe.get_doc("User", user)
	for method in ("_reset_password", "reset_password"):
		fn = getattr(user_doc, method, None)
		if callable(fn):
			try:
				return fn(send_email=False)
			except TypeError:
				continue
	return frappe.utils.get_url("/login#forgot")


@frappe.whitelist()
def get_member_renewal_fee(member):
	"""Fee the renew dialog should show for this member."""
	from btmhss_library.utils import get_renewal_fee

	frappe.only_for(STAFF_ROLES)
	return get_renewal_fee(frappe.db.get_value("Library Member", member, "member_category"))
