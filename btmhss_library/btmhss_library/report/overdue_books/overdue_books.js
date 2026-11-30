frappe.query_reports["Overdue Books"] = {
	filters: [
		{ fieldname: "member_category", label: __("Member Category"), fieldtype: "Select", options: "\nStudent\nAlumni\nTeacher\nParent\nGeneral Public" },
	],
};
