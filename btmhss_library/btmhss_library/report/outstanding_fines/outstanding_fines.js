frappe.query_reports["Outstanding Fines"] = {
	filters: [
		{ fieldname: "member_category", label: __("Member Category"), fieldtype: "Select", options: "\nStudent\nAlumni\nTeacher\nParent\nGeneral Public" },
	],
};
