// Copyright (c) 2026, Zoul Technologies Pvt Ltd and contributors
// For license information, please see license.txt

frappe.ui.form.on("Renewal Request", {
	refresh(frm) {
		if (frm.is_new() || frm.doc.status !== "Pending") return;
		const decide = (status) => {
			frm.set_value("status", status);
			frm.save().then(() => frappe.show_alert(__("Request {0}", [__(status)])));
		};
		frm.add_custom_button(__("Approve"), () => decide("Approved")).addClass("btn-primary");
		frm.add_custom_button(__("Reject"), () => {
			if (!frm.doc.decision_note) {
				frappe.msgprint(__("Please write the reason in Note / Reason first."));
				return;
			}
			decide("Rejected");
		});
	},
});
