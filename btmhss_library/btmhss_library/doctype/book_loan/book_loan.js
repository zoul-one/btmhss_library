// Copyright (c) 2026, Zoul Technologies Pvt Ltd and contributors
// For license information, please see license.txt

frappe.ui.form.on("Book Loan", {
	setup(frm) {
		frm.set_query("book_copy", () => ({ filters: { status: "Available" } }));
		frm.set_query("member", () => ({ filters: { status: "Active" } }));
	},

	refresh(frm) {
		const doc = frm.doc;
		if (doc.status === "Issued" && doc.due_date < frappe.datetime.get_today()) {
			const days = frappe.datetime.get_day_diff(frappe.datetime.get_today(), doc.due_date);
			frm.dashboard.set_headline_alert(__("Overdue by {0} day(s)", [days]), "red");
		}
		if (frm.is_new() || doc.status !== "Issued") return;

		frm.add_custom_button(__("Return Book"), () => {
			frappe.prompt(
				{ fieldname: "return_date", fieldtype: "Date", label: __("Return date"), default: frappe.datetime.get_today(), reqd: 1 },
				(v) => frm.call("return_book", v).then((r) => {
					const fine = r.message.fine;
					frappe.msgprint(fine ? __("Returned late. Fine: ₹{0}", [fine]) : __("Returned on time. No fine."));
					frm.reload_doc();
				}),
				__("Return Book"), __("Return")
			);
		}).addClass("btn-primary");

		frm.add_custom_button(__("Renew"), () => {
			frappe.new_doc("Renewal Request", { book_loan: doc.name, requested_via: "Librarian" });
		}, __("Actions"));

		frm.add_custom_button(__("Mark Lost"), () => {
			frappe.prompt(
				[
					{ fieldname: "replacement_charge", fieldtype: "Currency", label: __("Replacement charge") },
					{ fieldname: "reason", fieldtype: "Data", label: __("Note") },
				],
				(v) => frm.call("mark_lost", v).then(() => frm.reload_doc()),
				__("Mark Book Lost")
			);
		}, __("Actions"));
	},
});
