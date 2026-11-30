// Copyright (c) 2026, Zoul Technologies Pvt Ltd and contributors
// For license information, please see license.txt

frappe.ui.form.on("Library Member", {
	setup(frm) {
		frm.set_query("student", "children", () => ({
			filters: { member_category: "Student", status: ["!=", "Converted"] },
		}));
	},

	refresh(frm) {
		if (frm.is_new()) return;
		const doc = frm.doc;
		const non_student = ["Alumni", "Teacher", "Parent", "General Public"].includes(doc.member_category);

		frappe.db.count("Book Loan", { filters: { member: doc.name, status: "Issued" } }).then((n) => {
			frm.dashboard.add_indicator(__("Books on loan: {0}", [n]), n ? "orange" : "green");
		});

		if (doc.status === "Active") {
			frm.add_custom_button(__("Issue Book"), () => {
				frappe.prompt(
					{ fieldname: "accession", fieldtype: "Data", label: __("Scan or type accession number"), reqd: 1 },
					(v) =>
						frappe
							.call("btmhss_library.api.issue_book", { member: doc.name, accession_number: v.accession })
							.then((r) => {
								frappe.show_alert({ message: __("Issued. Due on {0}", [frappe.datetime.str_to_user(r.message.due_date)]), indicator: "green" });
								frm.reload_doc();
							}),
					__("Issue Book"), __("Issue")
				);
			});
		}

		if (non_student && !["Suspended", "Converted"].includes(doc.status)) {
			frm.add_custom_button(__("Renew Membership"), () => {
				frappe
					.call("btmhss_library.btmhss_library.doctype.library_member.library_member.get_member_renewal_fee", { member: doc.name })
					.then(({ message: fee }) => {
						const dialog = new frappe.ui.Dialog({
							title: __("Renew Membership"),
							fields: [
								{
									fieldtype: "HTML",
									options: `<p class="text-muted">${__("{0} renewal fee from Library Settings: {1}", [
										__(doc.member_category),
										format_currency(fee),
									])}</p>`,
								},
								{ fieldname: "fee_waived", fieldtype: "Check", label: __("Waive renewal fee") },
								{ fieldname: "fee", fieldtype: "Currency", label: __("Fee collected"), default: fee, depends_on: "eval:!doc.fee_waived" },
								{ fieldname: "mode_of_payment", fieldtype: "Select", label: __("Mode"), options: "Cash\nUPI\nOther", default: "Cash", depends_on: "eval:!doc.fee_waived" },
								{ fieldname: "receipt_number", fieldtype: "Data", label: __("Receipt number"), depends_on: "eval:!doc.fee_waived" },
							],
							primary_action_label: __("Renew"),
							primary_action(values) {
								dialog.hide();
								frm.call("renew_membership", values).then((r) => {
									frappe.msgprint(__("Renewed until {0}", [frappe.datetime.str_to_user(r.message)]));
									frm.reload_doc();
								});
							},
						});
						dialog.show();
					});
			}, __("Actions"));
		}

		if (doc.member_category === "Student" && doc.status !== "Converted") {
			if (doc.academic_status === "Studying") {
				frm.add_custom_button(__("Mark Course Completed"), () => {
					frappe.prompt(
						{ fieldname: "academic_status", fieldtype: "Select", label: __("Status"), options: "Completed\nExited", default: "Completed" },
						(v) => frm.call("mark_course_completed", v).then(() => frm.reload_doc())
					);
				}, __("Actions"));
			}
			frm.add_custom_button(__("Convert to Alumni"), () => {
				frappe.confirm(__("Create an alumni membership for {0}? The student record and history are kept.", [doc.full_name]), () =>
					frm.call("convert_to_alumni").then((r) => frappe.set_route("Form", "Library Member", r.message))
				);
			}, __("Actions"));
		}

		if (doc.status === "Suspended") {
			frm.add_custom_button(__("Lift Suspension"), () => frm.call("set_suspension", { suspend: 0 }).then(() => frm.reload_doc()), __("Actions"));
		} else if (doc.status === "Active") {
			frm.add_custom_button(__("Suspend"), () => {
				frappe.prompt({ fieldname: "reason", fieldtype: "Small Text", label: __("Reason"), reqd: 1 }, (v) =>
					frm.call("set_suspension", { suspend: 1, reason: v.reason }).then(() => frm.reload_doc())
				);
			}, __("Actions"));
		}

		if (!doc.user && doc.email) {
			frm.add_custom_button(__("Create Portal Login"), () =>
				frm.call("create_portal_user").then(() => {
					frappe.show_alert(__("Login created; a welcome email was sent."));
					frm.reload_doc();
				}), __("Actions"));
		}

		frm.add_custom_button(__("Borrowing History"), () =>
			frappe.set_route("List", "Book Loan", { member: doc.name }), __("View"));
		frm.add_custom_button(__("Fines"), () =>
			frappe.set_route("List", "Library Fine", { member: doc.name }), __("View"));
	},
});
