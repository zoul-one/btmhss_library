# Copyright (c) 2026, Zoul Technologies Pvt Ltd and contributors
# For license information, please see license.txt

import re

import frappe
from frappe import _
from frappe.model.document import Document
from frappe.utils import cint, now_datetime, today

from btmhss_library.notifications import send_application_received, send_application_rejected
from btmhss_library.utils import STAFF_ROLES

PROFILE_FIELDS = (
	"full_name",
	"mobile",
	"email",
	"address",
	"date_of_birth",
	"occupation",
	"educational_qualification",
	"academic_interests",
	"favourite_authors",
	"reading_habits",
)


class MembershipApplication(Document):
	def validate(self):
		self.applied_on = self.applied_on or today()
		self.normalise()
		if not cint(self.declaration):
			frappe.throw(_("Please accept the library rules to apply."))
		if self.applicant_category in ("Alumni", "Parent"):
			number, year = (
				(self.admission_number, self.admission_year)
				if self.applicant_category == "Alumni"
				else (self.child_admission_number, self.child_admission_year)
			)
			if not (number or "").strip() or not re.fullmatch(r"\d{4}", (year or "").strip()):
				frappe.throw(_("Admission number and a four-digit admission year are required."))
		if self.applicant_category == "Teacher" and not self.designation:
			frappe.throw(_("Designation is required for teachers."))
		if self.is_new():
			self.check_duplicates()

	def normalise(self):
		digits = re.sub(r"\D", "", self.mobile or "")
		if len(digits) == 12 and digits.startswith("91"):
			digits = digits[2:]
		if len(digits) != 10:
			frappe.throw(_("Mobile number must have 10 digits."))
		self.mobile = digits
		self.email = (self.email or "").strip().lower()
		for field in ("admission_number", "admission_year", "child_admission_number", "child_admission_year"):
			if self.get(field):
				self.set(field, self.get(field).strip())

	def check_duplicates(self):
		pending = frappe.db.get_value(
			"Membership Application",
			{"status": "Pending", "email": self.email, "name": ["!=", self.name or ""]},
		)
		if pending:
			frappe.throw(
				_("An application with this email is already waiting for review ({0}).").format(pending)
			)
		member = frappe.db.get_value(
			"Library Member",
			{
				"email": self.email,
				"member_category": self.applicant_category,
				"status": ["!=", "Converted"],
			},
		)
		if member:
			frappe.throw(
				_("You are already a {0} member ({1}). Please contact the library.").format(
					self.applicant_category, member
				)
			)

	def after_insert(self):
		send_application_received(self)

	def on_trash(self):
		if self.status == "Approved":
			frappe.throw(_("Approved applications are kept as records."))

	# ------------------------------------------------------------ review
	@frappe.whitelist()
	def approve(self, send_welcome=1):
		"""Create the member (the ID is generated on insert), the portal login and send the welcome pack."""
		frappe.only_for(STAFF_ROLES)
		if self.status != "Pending":
			frappe.throw(_("This application is already {0}.").format(self.status))

		member = self.make_member()
		self.db_set(
			{
				"status": "Approved",
				"library_member": member.name,
				"reviewed_by": frappe.session.user,
				"reviewed_on": now_datetime(),
			}
		)
		if cint(send_welcome):
			member.send_welcome_pack()
			self.db_set("welcome_sent", 1)
		return member.name

	@frappe.whitelist()
	def reject(self, reason):
		frappe.only_for(STAFF_ROLES)
		if self.status != "Pending":
			frappe.throw(_("This application is already {0}.").format(self.status))
		if not (reason or "").strip():
			frappe.throw(_("Please give a reason; it is sent to the applicant."))
		self.db_set(
			{
				"status": "Rejected",
				"rejection_reason": reason.strip(),
				"reviewed_by": frappe.session.user,
				"reviewed_on": now_datetime(),
			}
		)
		send_application_rejected(self)

	def make_member(self):
		profile = {f: self.get(f) for f in PROFILE_FIELDS}
		categories = [r.book_category for r in self.preferred_categories]

		if self.applicant_category == "Alumni":
			student_id = f"{self.admission_number}/{self.admission_year}"
			student = frappe.db.get_value(
				"Library Member", student_id, ["member_category", "converted_to"], as_dict=True
			)
			if student and student.converted_to:
				frappe.throw(
					_("{0} is already an alumni member ({1}).").format(student_id, student.converted_to)
				)
			if student and student.member_category == "Student":
				# keep the student's borrowing history by converting the existing record
				alumni_name = frappe.get_doc("Library Member", student_id).convert_to_alumni()
				member = frappe.get_doc("Library Member", alumni_name)
				member.update(profile)
				member.set("preferred_categories", [{"book_category": c} for c in categories])
				member.save()
				return member

		member = frappe.new_doc("Library Member")
		member.update(profile)
		member.member_category = self.applicant_category
		member.joining_date = today()
		member.set("preferred_categories", [{"book_category": c} for c in categories])

		if self.applicant_category == "Alumni":
			member.admission_number, member.admission_year = self.admission_number, self.admission_year
		elif self.applicant_category == "Teacher":
			member.designation, member.department = self.designation, self.department
			if self.teacher_joining_date:
				member.joining_date = self.teacher_joining_date
		elif self.applicant_category == "Parent":
			child = f"{self.child_admission_number}/{self.child_admission_year}"
			if frappe.db.get_value("Library Member", child, "member_category") != "Student":
				frappe.throw(
					_(
						"No student member {0} was found. Check the child's admission number and year, "
						"or register the student first."
					).format(child)
				)
			member.append("children", {"student": child})

		member.flags.skip_registration_email = True  # the welcome pack replaces it
		member.insert()
		return member
