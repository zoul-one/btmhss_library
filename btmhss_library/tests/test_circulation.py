"""Integration tests against a test site.

bench --site test_site set-config allow_tests true
bench --site test_site run-tests --app btmhss_library
"""

import frappe

try:  # Frappe v16
	from frappe.tests import IntegrationTestCase as FrappeTestCase
except ImportError:  # Frappe v15
	from frappe.tests.utils import FrappeTestCase
from frappe.utils import add_days, today


class TestCirculation(FrappeTestCase):
	@classmethod
	def setUpClass(cls):
		super().setUpClass()
		settings = frappe.get_doc("Library Settings")
		settings.update(
			{
				"max_books": 2,
				"max_books_teacher": 2,
				"loan_days": 14,
				"reminder_day": 13,
				"fine_per_day": 5,
				"max_renewals": 1,
				"membership_validity_days": 365,
				"renewal_alert_day": 364,
				"enable_email_notifications": 0,
			}
		)
		settings.save()
		if not frappe.db.exists("Book Category", "Fiction"):
			frappe.get_doc({"doctype": "Book Category", "category_name": "Fiction"}).insert()
		cls.book = frappe.get_doc(
			{"doctype": "Library Book", "title": "Test Book", "author": "Test Author", "category": "Fiction"}
		).insert()
		cls.copies = cls.book.add_copies(count=3)

	def make_student(self, adm):
		name = f"{adm}/2026"
		if frappe.db.exists("Library Member", name):
			return frappe.get_doc("Library Member", name)
		return frappe.get_doc(
			{
				"doctype": "Library Member",
				"member_category": "Student",
				"full_name": f"Student {adm}",
				"admission_number": str(adm),
				"admission_year": "2026",
			}
		).insert()

	def test_student_id_format(self):
		self.assertEqual(self.make_student(90125).name, "90125/2026")

	def test_teacher_ids_increment(self):
		def teacher(n):
			return (
				frappe.get_doc(
					{
						"doctype": "Library Member",
						"member_category": "Teacher",
						"full_name": f"Teacher {n}",
						"designation": "HSST",
						"joining_date": "2026-06-01",
					}
				)
				.insert()
				.name
			)

		first, second = teacher(1), teacher(2)
		self.assertTrue(first.startswith("T") and first.endswith("/2026"))
		self.assertEqual(int(second[1:4]), int(first[1:4]) + 1)

	def test_parent_id_and_second_parent(self):
		self.make_student(90200)

		def parent(n):
			return (
				frappe.get_doc(
					{
						"doctype": "Library Member",
						"member_category": "Parent",
						"full_name": f"Parent {n}",
						"mobile": f"98470000{n:02d}",
						"children": [{"student": "90200/2026"}],
					}
				)
				.insert()
				.name
			)

		self.assertEqual(parent(1), "P90200/2026")
		self.assertEqual(parent(2), "P90200/2026-2")

	def test_two_book_limit_and_late_return_fine(self):
		member = self.make_student(90300)
		issue_date = add_days(today(), -16)  # Day 1 = 16 days ago
		loans = []
		for acc in self.copies[:2]:
			loans.append(
				frappe.get_doc(
					{
						"doctype": "Book Loan",
						"member": member.name,
						"book_copy": acc,
						"issue_date": issue_date,
					}
				).insert()
			)
		self.assertEqual(str(loans[0].due_date), add_days(issue_date, 13))
		with self.assertRaises(frappe.ValidationError):
			frappe.get_doc(
				{"doctype": "Book Loan", "member": member.name, "book_copy": self.copies[2]}
			).insert()
		result = loans[0].return_book()
		# issued 16 days ago: due 3 days ago (day 14), today is day 17 -> 3 overdue days
		self.assertEqual(result["fine"], 15)
		self.assertEqual(frappe.db.get_value("Book Copy", self.copies[0], "status"), "Available")
		loans[1].return_book()

	def test_expired_member_cannot_borrow(self):
		member = frappe.get_doc(
			{
				"doctype": "Library Member",
				"member_category": "General Public",
				"full_name": "Old Member",
				"mobile": "9847111111",
				"email": "old.member@example.com",
				"address": "Thurayur",
				"joining_date": add_days(today(), -400),
			}
		).insert()
		self.assertEqual(str(member.valid_until), add_days(today(), -36))
		member.db_set("status", "Expired")
		with self.assertRaises(frappe.ValidationError):
			frappe.get_doc(
				{"doctype": "Book Loan", "member": member.name, "book_copy": self.copies[2]}
			).insert()


class TestMembershipApplication(FrappeTestCase):
	def test_approval_creates_member_with_generated_id(self):
		frappe.db.set_single_value("Library Settings", "enable_email_notifications", 0)
		application = frappe.get_doc(
			{
				"doctype": "Membership Application",
				"applicant_category": "General Public",
				"full_name": "Applicant One",
				"mobile": "+91 98470 66666",
				"email": "applicant.one@example.com",
				"address": "Thurayur",
				"declaration": 1,
			}
		).insert()
		self.assertEqual(application.status, "Pending")
		self.assertEqual(application.mobile, "9847066666")

		member_id = application.approve(send_welcome=0)
		application.reload()
		self.assertEqual(application.status, "Approved")
		self.assertEqual(application.library_member, member_id)
		self.assertTrue(member_id.startswith("G") and "/" in member_id)
		member = frappe.get_doc("Library Member", member_id)
		self.assertEqual(member.status, "Active")
		self.assertTrue(member.valid_until)

	def test_duplicate_pending_application_is_refused(self):
		data = {
			"doctype": "Membership Application",
			"applicant_category": "General Public",
			"full_name": "Applicant Two",
			"mobile": "9847077777",
			"email": "applicant.two@example.com",
			"address": "Thurayur",
			"declaration": 1,
		}
		frappe.get_doc(data).insert()
		with self.assertRaises(frappe.ValidationError):
			frappe.get_doc(data).insert()


class TestRenewalFee(FrappeTestCase):
	def test_category_fee_overrides_default_and_waiver_is_zero(self):
		from btmhss_library.utils import get_renewal_fee

		settings = frappe.get_doc("Library Settings")
		settings.renewal_fee_default = 100
		settings.set("renewal_fees", [{"member_category": "General Public", "fee": 250}])
		settings.enable_email_notifications = 0
		settings.save()

		self.assertEqual(get_renewal_fee("General Public"), 250)
		self.assertEqual(get_renewal_fee("Alumni"), 100)
		self.assertEqual(get_renewal_fee("Student"), 0)

		member = frappe.get_doc(
			{
				"doctype": "Library Member",
				"member_category": "General Public",
				"full_name": "Fee Payer",
				"mobile": "9847088888",
				"email": "fee.payer@example.com",
				"address": "Thurayur",
			}
		).insert()
		charged = frappe.get_doc({"doctype": "Membership Renewal", "member": member.name}).insert()
		self.assertEqual(charged.fee, 250)
		waived = frappe.get_doc(
			{"doctype": "Membership Renewal", "member": member.name, "fee_waived": 1}
		).insert()
		self.assertEqual(waived.fee, 0)
