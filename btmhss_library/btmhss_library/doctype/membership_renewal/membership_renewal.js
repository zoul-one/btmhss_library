// Copyright (c) 2026, Zoul Technologies Pvt Ltd and contributors
// For license information, please see license.txt

const FEE_METHOD = "btmhss_library.btmhss_library.doctype.library_member.library_member.get_member_renewal_fee";

frappe.ui.form.on("Membership Renewal", {
	setup(frm) {
		frm.set_query("member", () => ({
			filters: { member_category: ["in", ["Alumni", "Teacher", "Parent", "General Public"]] },
		}));
	},

	member(frm) {
		if (!frm.doc.member || frm.doc.fee_waived) return;
		frappe.call(FEE_METHOD, { member: frm.doc.member }).then(({ message }) => frm.set_value("fee", message));
	},

	fee_waived(frm) {
		if (frm.doc.fee_waived) frm.set_value("fee", 0);
		else frm.trigger("member");
	},
});
