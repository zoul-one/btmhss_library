frappe.query_reports["Most Borrowed Books"] = {
	filters: [
		{ fieldname: "from_date", label: __("From Date"), fieldtype: "Date", default: frappe.datetime.add_months(frappe.datetime.get_today(), -12), reqd: 1 },
		{ fieldname: "to_date", label: __("To Date"), fieldtype: "Date", default: frappe.datetime.get_today(), reqd: 1 },
		{ fieldname: "category", label: __("Category"), fieldtype: "Link", options: "Book Category" },
		{ fieldname: "order", label: __("Show"), fieldtype: "Select", options: "Most borrowed\nLeast borrowed", default: "Most borrowed" },
		{ fieldname: "limit", label: __("Rows"), fieldtype: "Int", default: 25 },
	],
};
