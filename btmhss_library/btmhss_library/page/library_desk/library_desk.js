// Library Desk: one screen for the issue counter. A USB barcode scanner types the
// code and presses Enter, so scanning a member card then a book issues it.
frappe.pages["library-desk"].on_page_load = function (wrapper) {
	const page = frappe.ui.make_app_page({ parent: wrapper, title: __("Library Desk"), single_column: true });
	new LibraryDesk(page);
};

class LibraryDesk {
	constructor(page) {
		this.page = page;
		this.$body = $(`
			<div class="library-desk">
				<div class="desk-stats row mb-4"></div>
				<div class="row">
					<div class="col-md-6"><div class="frappe-card p-4 mb-4">
						<h5>${__("Issue")}</h5><div class="issue-form"></div><div class="member-info mt-3"></div>
					</div></div>
					<div class="col-md-6"><div class="frappe-card p-4 mb-4">
						<h5>${__("Return")}</h5><div class="return-form"></div><div class="return-info mt-3"></div>
					</div></div>
				</div>
			</div>`).appendTo(page.body);
		this.make_forms();
		this.refresh_stats();
		page.set_primary_action(__("Refresh"), () => this.refresh_stats(), "refresh");
	}

	make_forms() {
		this.issue = new frappe.ui.FieldGroup({
			parent: this.$body.find(".issue-form"),
			fields: [
				{ fieldname: "member", fieldtype: "Link", options: "Library Member", label: __("Membership ID"),
				  change: () => this.show_member() },
				{ fieldname: "accession", fieldtype: "Data", label: __("Book accession number") },
				{ fieldname: "issue_btn", fieldtype: "Button", label: __("Issue Book"), click: () => this.issue_book() },
			],
		});
		this.issue.make();
		this.on_enter(this.issue, "accession", () => this.issue_book());

		this.ret = new frappe.ui.FieldGroup({
			parent: this.$body.find(".return-form"),
			fields: [
				{ fieldname: "accession", fieldtype: "Data", label: __("Book accession number") },
				{ fieldname: "return_btn", fieldtype: "Button", label: __("Return Book"), click: () => this.return_book() },
			],
		});
		this.ret.make();
		this.on_enter(this.ret, "accession", () => this.return_book());
	}

	on_enter(group, fieldname, fn) {
		group.get_field(fieldname).$input.on("keydown", (e) => {
			if (e.key === "Enter") { e.preventDefault(); fn(); }
		});
	}

	show_member() {
		const member = this.issue.get_value("member");
		const $info = this.$body.find(".member-info").empty();
		if (!member) return;
		frappe.call("btmhss_library.api.get_member_status", { member }).then(({ message: m }) => {
			const loans = m.loans.map((l) =>
				`<li>${frappe.utils.escape_html(l.book_title)} — ${__("due")} ${frappe.datetime.str_to_user(l.due_date)}</li>`).join("");
			$info.html(`
				<div><b>${frappe.utils.escape_html(m.full_name)}</b> · ${m.category} · ${m.status}</div>
				<div>${__("Books on loan")}: ${m.loans.length} / ${m.limit}</div>
				<div>${__("Outstanding fines")}: ${format_currency(m.outstanding_fines)}</div>
				${m.block_reason ? `<div class="text-danger mt-2">${frappe.utils.escape_html(m.block_reason)}</div>` : ""}
				<ul class="mt-2">${loans}</ul>`);
			this.issue.get_field("accession").$input.focus();
		});
	}

	issue_book() {
		const { member, accession } = this.issue.get_values() || {};
		if (!member || !accession) return frappe.msgprint(__("Scan the member card and the book."));
		frappe.call("btmhss_library.api.issue_book", { member, accession_number: accession }).then(({ message: r }) => {
			frappe.show_alert({ message: __("{0} issued. Due {1}", [r.book_title, frappe.datetime.str_to_user(r.due_date)]), indicator: "green" }, 7);
			this.issue.set_value("accession", "");
			this.show_member();
			this.refresh_stats();
		});
	}

	return_book() {
		const accession = this.ret.get_value("accession");
		if (!accession) return;
		frappe.call("btmhss_library.api.return_book", { accession_number: accession }).then(({ message: r }) => {
			const fine = r.fine ? `<div class="text-danger">${__("Late. Fine")}: ${format_currency(r.fine)}</div>` : `<div class="text-success">${__("On time")}</div>`;
			this.$body.find(".return-info").html(
				`<div><b>${frappe.utils.escape_html(r.book_title)}</b> ${__("returned by")} ${frappe.utils.escape_html(r.member_name)} (${r.member})</div>${fine}`);
			this.ret.set_value("accession", "");
			this.ret.get_field("accession").$input.focus();
			this.refresh_stats();
		});
	}

	refresh_stats() {
		frappe.call("btmhss_library.api.get_dashboard_stats").then(({ message: s }) => {
			const card = (label, value, color) =>
				`<div class="col-6 col-md-2 mb-2"><div class="frappe-card p-3 text-center">
					<div class="text-muted small">${label}</div><div class="h4 mb-0 ${color || ""}">${value}</div></div></div>`;
			this.$body.find(".desk-stats").html([
				card(__("Active members"), s.active_members),
				card(__("Available copies"), s.available_copies),
				card(__("Issued"), s.issued_copies),
				card(__("Due today"), s.due_today, s.due_today ? "text-warning" : ""),
				card(__("Overdue"), s.overdue_loans, s.overdue_loans ? "text-danger" : ""),
				card(__("Unpaid fines"), format_currency(s.outstanding_fines)),
			].join(""));
		});
	}
}
