// Copyright (c) 2026, Zoul Technologies Pvt Ltd and contributors
// For license information, please see license.txt

frappe.ui.form.on("Membership Application", {
	refresh(frm) {
		const doc = frm.doc;
		const theme = { Pending: "orange", Approved: "green", Rejected: "red" }[doc.status];
		if (!frm.is_new()) frm.page.set_indicator(__(doc.status), theme);

		if (doc.library_member) {
			frm.add_custom_button(__("Open Member"), () => frappe.set_route("Form", "Library Member", doc.library_member));
		}
		if (frm.is_new() || doc.status !== "Pending") return;

		frm.add_custom_button(__("Approve"), () => {
			frappe.confirm(
				__("Create the membership for {0}, generate the member ID and email the digital card with login details?", [doc.full_name]),
				() =>
					frm.call("approve").then((r) => {
						frappe.msgprint({
							title: __("Membership created"),
							indicator: "green",
							message: __("Member ID {0} was created and the welcome email was sent to {1}.", [`<b>${r.message}</b>`, doc.email]),
						});
						frm.reload_doc();
					})
			);
		}).addClass("btn-primary");

		frm.add_custom_button(__("Reject"), () => {
			frappe.prompt(
				{ fieldname: "reason", fieldtype: "Small Text", label: __("Reason (emailed to the applicant)"), reqd: 1 },
				(v) => frm.call("reject", v).then(() => frm.reload_doc()),
				__("Reject Application"),
				__("Reject")
			);
		});
	},
});
