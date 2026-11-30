// Copyright (c) 2026, Zoul Technologies Pvt Ltd and contributors
// For license information, please see license.txt

frappe.ui.form.on("Library Fine", {
	refresh(frm) {
		const doc = frm.doc;
		if (frm.is_new() || !(doc.outstanding_amount > 0)) return;

		frm.add_custom_button(__("Record Payment"), () => {
			frappe.new_doc("Fine Payment", { library_fine: doc.name, amount: doc.outstanding_amount });
		}).addClass("btn-primary");

		if (frappe.user.has_role(["Library Administrator", "System Manager"])) {
			frm.add_custom_button(__("Waive Fine"), () => {
				frappe.prompt(
					[
						{ fieldname: "amount", fieldtype: "Currency", label: __("Amount to waive"), default: doc.outstanding_amount, reqd: 1 },
						{ fieldname: "reason", fieldtype: "Small Text", label: __("Reason"), reqd: 1 },
					],
					(v) => frm.call("waive", v).then(() => frm.reload_doc()),
					__("Waive Fine")
				);
			});
		}
	},
});
