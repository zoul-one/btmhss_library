// Copyright (c) 2026, Zoul Technologies Pvt Ltd and contributors
// For license information, please see license.txt

frappe.ui.form.on("Library Book", {
	setup(frm) {
		frm.set_query("category", () => ({ filters: { parent_category: ["is", "not set"] } }));
		frm.set_query("sub_category", () => ({ filters: { parent_category: frm.doc.category || "" } }));
	},

	category(frm) {
		frm.set_value("sub_category", null);
	},

	refresh(frm) {
		if (frm.is_new()) return;
		frm.add_custom_button(__("Add Copies"), () => {
			frappe.prompt(
				[
					{ fieldname: "count", fieldtype: "Int", label: __("Number of copies"), default: 1, reqd: 1 },
					{ fieldname: "shelf_number", fieldtype: "Data", label: __("Shelf number") },
					{ fieldname: "rack_number", fieldtype: "Data", label: __("Rack number") },
					{ fieldtype: "Column Break" },
					{ fieldname: "purchase_date", fieldtype: "Date", label: __("Purchase date") },
					{ fieldname: "purchase_price", fieldtype: "Currency", label: __("Price per copy") },
					{ fieldname: "donated_by", fieldtype: "Data", label: __("Donated by") },
				],
				(v) => frm.call("add_copies", v).then((r) => {
					frappe.msgprint(__("Created accession numbers: {0}", [r.message.join(", ")]));
					frm.reload_doc();
				}),
				__("Add Copies"), __("Create")
			);
		});
		frm.add_custom_button(__("View Copies"), () => frappe.set_route("List", "Book Copy", { book: frm.doc.name }));
	},
});
