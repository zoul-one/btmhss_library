// The issue/return desk moved to the Vue app at /library/desk.
// This page stays only so old bookmarks and search results to /app/library-desk keep working.
frappe.pages["library-desk"].on_page_load = function (wrapper) {
	frappe.ui.make_app_page({ parent: wrapper, title: __("Library Desk"), single_column: true });
	$(wrapper)
		.find(".layout-main-section")
		.html(`<p class="text-muted p-4">${__("Opening the Library Desk…")}</p>`);
	window.location.replace("/library/desk");
};
