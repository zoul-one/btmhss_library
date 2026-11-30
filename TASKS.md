# BTMHSS Library – Development Task List

Each task names the files it touches and the check that closes it. Tasks marked **[code included]** are implemented in this app; **[to do]** tasks need work on the live site (configuration, data, print formats, training).

Estimates assume one Frappe developer; P1/P2/P3 = SRS implementation phases.

---

## 0. Environment (P1, 2 days)

| ID | Task | Files / commands | Done when |
| --- | --- | --- | --- |
| T0.1 | Install Frappe v15 bench on Ubuntu 22.04/24.04 (Python 3.11, Node 18, MariaDB 10.6, Redis) | `bench init frappe-bench --frappe-branch version-15` | `bench start` runs |
| T0.2 | Install this app on a dev site and a test site | see README | App appears in `/app` |
| T0.3 | Private Git repository; `main` = production, `develop` = staging | — | First commit pushed |
| T0.4 | Staging server + production server, SSL with `bench setup lets-encrypt` | — | HTTPS works |
| T0.5 | Daily backups: `bench --site <site> backup --with-files` via cron, copied off-server | crontab | Restore tested once |

## 1. Masters and settings (P1, 3 days)

| ID | Task | Files | Done when |
| --- | --- | --- | --- |
| T1.1 **[code included]** | **Library Settings** (Single): loan limit 2, loan days 14, reminder day 13, ₹5/day, max renewals, 365-day validity, alert day 364, yearly sequence reset, email switch | `doctype/library_settings/*` | Changing a number changes behaviour without code |
| T1.2 **[code included]** | Roles: Library Administrator, Librarian, Library Management, Library Member (portal only) | `setup/install.py` | Roles exist after install |
| T1.3 **[code included]** | **Book Category** with parent for two-level category/subcategory; 18 SRS categories seeded | `doctype/book_category/*`, `setup/install.py` | Subcategory of a subcategory is rejected |
| T1.4 **[to do]** | Create staff users and assign roles | Desk › User | Each staff member logs in with the right menus |

## 2. Membership (P1, 6 days)

| ID | Task | Files | Done when |
| --- | --- | --- | --- |
| T2.1 **[code included]** | **Library Member** DocType: 5 categories, category-specific sections (`depends_on`), General Public mandatory fields (`mandatory_depends_on`), reading profile | `doctype/library_member/library_member.json` | Form shows only relevant fields per category |
| T2.2 **[code included]** | ID generation in `autoname()`: `125/2026`, `A125/2026`, `T001/2026`, `P125/2026` (+`-2` for second parent), `G001/2026`; T/G numbers from `getseries()` (row-locked) | `library_member.py › generate_membership_id` | Test `test_teacher_ids_increment`, `test_parent_id_and_second_parent` pass |
| T2.3 **[code included]** | Duplicate prevention: same ID rejected; same mobile/email in same category rejected (students exempt, siblings share phones) | `check_duplicates` | Second registration with same mobile fails |
| T2.4 **[code included]** | Mobile normalised to 10 digits (+91 stripped), email lowercased | `normalise_contact` | `+91 98470 12345` saves as `9847012345` |
| T2.5 **[code included]** | Non-student validity = join + 364 days (Day 365) | `validate`, `utils.compute_valid_until` | `test_validity_365_days_inclusive` passes |
| T2.6 **[code included]** | Student expiry by academic status; **Mark Course Completed** button | `mark_course_completed`, form JS | Completed student cannot borrow |
| T2.7 **[code included]** | **Convert to Alumni**: new A-ID, student record kept as `Converted`, portal login moves across, history visible via `get_member_ids()` | `convert_to_alumni`, `utils.get_member_ids` | Alumni portal shows old student loans |
| T2.8 **[code included]** | Parent ↔ children child table (**Library Member Child**) | `doctype/library_member_child/*` | Parent must list ≥1 student |
| T2.9 **[code included]** | **Membership Renewal** DocType + button: +365 days from old expiry (early renewal loses no days), history kept, deletion blocked | `doctype/membership_renewal/*` | Member valid_until moves; history row exists |
| T2.10 **[code included]** | Suspend / lift suspension with reason | `set_suspension` | Suspended member cannot borrow |
| T2.11 **[code included]** | **Create Portal Login**: Website User with Library Member role, welcome email | `create_portal_user` | Member can log in to `/library` |
| T2.12 **[to do]** | Membership card print format (name, ID, Code 128 barcode of ID, photo) | Print Format (Jinja) on Library Member | Card prints on CR80 or A4 sheet |

## 3. Catalogue (P1, 4 days)

| ID | Task | Files | Done when |
| --- | --- | --- | --- |
| T3.1 **[code included]** | **Library Book** (title level): all SRS 3.1 fields, cover image, ISBN cleaned, subcategory must belong to category | `doctype/library_book/*` | Wrong subcategory is rejected |
| T3.2 **[code included]** | **Book Copy** (copy level): accession number unique, auto `000001…` if blank, barcode field, shelf/rack, purchase, donated by, status | `doctype/book_copy/*` | Every copy has its own accession number |
| T3.3 **[code included]** | **Add Copies** button: create N copies at once | `library_book.py › add_copies` | 5 copies created in one step |
| T3.4 **[code included]** | Total / available / issued / damaged-lost counts kept on the book | `utils.update_book_counts` | Counts change instantly on issue/return |
| T3.5 **[code included]** | Status guard: a copy on loan cannot be set to another status by hand | `book_copy.py › validate` | Error shown |
| T3.6 **[to do]** | Spine label print format: 24 labels per A4, accession + barcode + shelf | Print Format on Book Copy | Labels scan correctly |
| T3.7 **[to do]** (optional) | ISBN lookup button (Open Library API) to pre-fill title/author/publisher | `library_book.js` | Typing an ISBN fills fields |

## 4. Circulation (P1, 6 days)

| ID | Task | Files | Done when |
| --- | --- | --- | --- |
| T4.1 **[code included]** | **Book Loan**: due = issue + 13 (Day 14), reminder = issue + 12 (Day 13) | `doctype/book_loan/*`, `utils.py` | `test_due_date_is_day_14` passes |
| T4.2 **[code included]** | Issue checks: member active and valid, ≤2 open loans (teacher limit configurable), copy available, optional unpaid-fine limit; member and copy rows locked | `validate_can_issue`, `utils.get_borrow_block_reason` | `test_two_book_limit…`, `test_expired_member_cannot_borrow` pass |
| T4.3 **[code included]** | **Return Book**: closes loan, copy → Available, fine calculated | `return_book` | Late return shows fine |
| T4.4 **[code included]** | **Mark Lost** with replacement charge added to the fine | `mark_lost` | Copy shows Lost, fine includes charge |
| T4.5 **[code included]** | Loans cannot be deleted | `on_trash` | Delete is refused |
| T4.6 **[code included]** | Import of old returned loans keeps original dates (`frappe.flags.in_import`) | `is_history_import` | Historical rows import without errors |
| T4.7 **[code included]** | **Renewal Request**: limit, overdue rule, reservation block, approve/reject with note, new due date from old due date or renewal date (setting) | `doctype/renewal_request/*` | Reserved book cannot be renewed |
| T4.8 **[code included]** | **Book Reservation** (basic) so the renewal rule works; fulfilled automatically on issue | `doctype/book_reservation/*` | Reservation closes when that member borrows |
| T4.9 **[code included]** | **Library Desk** (now the Vue page `/library/desk`, see 8B): scan member card → see loans/fines/blocks → scan book → issue; scan book → return; live counters | `page/library_desk/*`, `api.issue_book`, `api.return_book` | A full issue takes two scans |

## 5. Fines (P1, 3 days)

| ID | Task | Files | Done when |
| --- | --- | --- | --- |
| T5.1 **[code included]** | **Library Fine**: one per loan, overdue days × ₹5 + extra charge, paid/waived/outstanding, status | `doctype/library_fine/*` | `test_fine_table_from_srs` passes |
| T5.2 **[code included]** | `sync_fine()` used at return and nightly; full waiver stops accumulation | `library_fine.py › sync_fine` | Fine grows daily until return |
| T5.3 **[code included]** | **Fine Payment** with receipt number `RCPT-2026-00001`, cannot exceed outstanding, updates fine | `doctype/fine_payment/*` | Fine shows Paid |
| T5.4 **[code included]** | **Waive Fine**: administrators only, mandatory reason, logged with date and amount | `LibraryFine.waive` | Librarian cannot waive |
| T5.5 **[to do]** | Payment receipt print format | Print Format on Fine Payment | Receipt prints |

## 6. Automation and email (P2, 4 days)

| ID | Task | Files | Done when |
| --- | --- | --- | --- |
| T6.1 **[code included]** | Nightly 00:30: update overdue fines, expire non-student memberships | `tasks.daily_maintenance`, `hooks.py` | Expired members change status overnight |
| T6.2 **[code included]** | 08:00: Day 13 reminder, overdue notice (once), Day 364 renewal alert; missed days caught up | `tasks.daily_notifications` | Email Queue shows the messages |
| T6.3 **[code included]** | Templates for registration, issue, return, Day 13 reminder (SRS wording), overdue, fine, renewal alert, expiry, renewal decision | `notifications.py` | Each event sends one email |
| T6.4 **[code included]** | Mail failure never blocks the desk; errors go to Error Log | `notify()` | Desk works with email off |
| T6.5 **[to do]** | Configure Email Account (school domain) with SPF/DKIM | Desk › Email Account | Test mail reaches Gmail inbox, not spam |
| T6.6 **[to do]** (later) | SMS / WhatsApp: add `send_sms` branch in `notify()` using Frappe SMS Settings or a WhatsApp provider | `notifications.py` | Optional channel works |

## 7. Member portal (P2, 4 days)

| ID | Task | Files | Done when |
| --- | --- | --- | --- |
| T7.1 **[code included]** | `/library` page: membership card, books with me, due dates, renewal request, fines, history (incl. student history for alumni), recommendations, catalogue search | `www/library.html`, `www/library.py`, `api.get_my_library` | Works on a phone |
| T7.2 **[code included]** | Row-level security: portal members see only their own records in every DocType | `permissions.py`, `hooks.py` | Changing a URL to another member's loan is refused |
| T7.3 **[code included]** | Public catalogue search API (guest allowed, max 50 rows) | `api.search_catalogue` | Search works logged out |
| T7.4 **[code included]** | Profile update API limited to allowed fields | `api.update_my_profile` | Name/ID cannot be changed by member |
| T7.5 **[to do]** | Profile edit form on the portal calling `update_my_profile` | `www/library.html` | Member edits mobile and interests |

## 8. Reports and dashboard (P3, 5 days)

| ID | Task | Files | Done when |
| --- | --- | --- | --- |
| T8.1 **[code included]** | Overdue Books (live fine to date) | `report/overdue_books/*` | Matches Book Loan list |
| T8.2 **[code included]** | Outstanding Fines by member | `report/outstanding_fines/*` | Totals match Library Fine |
| T8.3 **[code included]** | Most / Least Borrowed Books with chart | `report/most_borrowed_books/*` | Zero-loan books appear in Least |
| T8.4 **[code included]** | Monthly Circulation: issues by member category, returns, renewals, line chart | `report/monthly_circulation/*` | Hand count of one month matches |
| T8.5 **[code included]** | Reading Trends by category, author or language × member category | `report/reading_trends/*` | Popular authors listed |
| T8.6 **[code included]** | Membership Summary: active/expired/suspended, new, renewals, with fines | `report/membership_summary/*` | Totals match member list |
| T8.7 **[code included]** | Dashboard stats API (SRS section 8) | `api.get_dashboard_stats` | Library Desk counters correct |
| T8.8 **[to do]** | Workspace "Library" with shortcuts, Number Cards and Dashboard Charts; export it to the app with `bench export-fixtures` or Developer Mode | Workspace | Management sees one-screen overview |
| T8.9 | Excel/PDF export | Built into Frappe report view | Export buttons work |

## 8A. Navigation (P1, 1 day)

| ID | Task | Files | Done when |
| --- | --- | --- | --- |
| T8A.1 **[code included]** | App logo (SVG) | `public/images/btmhss_library_logo.svg` | Logo shows on the Apps screen |
| T8A.2 **[code included]** | Apps-screen tile, staff only | `hooks.add_to_apps_screen`, `permissions.has_app_permission` | Librarian sees the tile; portal members don't |
| T8A.3 **[code included]** | Left-rail Dock entry "Library" | `dock/btmhss_library/btmhss_library.json` | Rail shows Library |
| T8A.4 **[code included]** | Sidebar with every library DocType, links to the Vue desk and dashboard, 6 reports and the member portal link | `btmhss_library/sidebar/btmhss_library/btmhss_library.json` | All documents open from the sidebar |
| T8A.6 **[code included]** | Workspace "BTMHSS Library": the page `/desk/btmhss-library` opens (shortcuts to the Vue desk and dashboard, counts of loans, unpaid fines and pending renewals, cards for every DocType and report) | `btmhss_library/workspace/btmhss_library/btmhss_library.json` | App tile opens without "Page not found" |
| T8A.5 **[to do]** | To change the sidebar later: edit it on a developer-mode site and export, so the JSON stays in git | Desk › Sidebar | Change visible after migrate |

## 8B. Vue + frappe-ui app (P2, 6 days)

| ID | Task | Files | Done when |
| --- | --- | --- | --- |
| T8B.1 **[code included]** | Vite + Vue 3 + frappe-ui 1.2 project, served at `/library` with boot data and deep links | `frontend/`, `package.json`, `www/library.py`, `hooks.website_route_rules` | `bench build` produces the page |
| T8B.2 **[code included]** | Member pages: home, catalogue, book, history, fines, profile; desktop sidebar and phone bottom tabs; dark mode | `frontend/src/pages/*` | Works at 390px and 1440px |
| T8B.3 **[code included]** | Staff pages: Library desk (replaces the old desk Page) and dashboard with charts | `Desk.vue`, `Dashboard.vue` | Two scans issue a book |
| T8B.4 **[code included]** | APIs for the app: session, book detail, reserve/cancel, profile, fines history, dashboard charts | `api.py` | All pages load real data |
| T8B.6 **[code included]** | Old `/app/library-desk` Page kept as a redirect to `/library/desk`, so bookmarks don't break | `page/library_desk/*` | Opening the old URL lands on the new desk |
| T8B.5 **[to do]** | Test on the live site with real members and a USB scanner | — | Librarian signs off |

## 8C. Membership applications (P2, 3 days)

| ID | Task | Files | Done when |
| --- | --- | --- | --- |
| T8C.1 **[code included]** | **Membership Application** DocType with validation and duplicate checks | `doctype/membership_application/*` | Second pending application with same email is refused |
| T8C.2 **[code included]** | Public form `/library/apply` (rate-limited, 5 per hour per visitor) | `Apply.vue`, `api.submit_membership_application`, `www/library.py` | A guest can apply without logging in |
| T8C.3 **[code included]** | Approve → member + ID + portal login + welcome pack; Reject → reason emailed | `membership_application.py`, `library_member.send_welcome_pack` | Approval test passes |
| T8C.4 **[code included]** | Digital card: print format (CR80, QR), `/library/card` page, inline email card | `print_format/membership_card`, `Card.vue`, `notifications.email_welcome_pack` | PDF attached to the welcome email |
| T8C.5 **[to do]** | Set `host_name`, configure outgoing email, send a real test application end to end | Site config | Applicant receives card and can log in |

## 8D. Renewal fees, workspace counts, credits (P2, 1 day)

| ID | Task | Files | Done when |
| --- | --- | --- | --- |
| T8D.1 **[code included]** | Renewal fee: default + per-category table in Library Settings; auto-filled on renewal, can be waived; shown in emails and the portal | `membership_renewal_fee`, `library_settings`, `membership_renewal`, `utils.get_renewal_fee` | `TestRenewalFee` passes |
| T8D.2 **[code included]** | Workspace counts fixed (Frappe drops 5-item filters); Unpaid Fines counts Unpaid + Partly Paid; new Paid Fines shortcut | `workspace/btmhss_library` | Counts match the fine list |
| T8D.3 **[code included]** | © BTMHSS Thurayur and Zoul Technologies Pvt Ltd (zoul.one) in the app footer and workspace; © BTMHSS Thurayur in email footers | `AppFooter.vue`, `notifications.py`, workspace | Visible on every page |
| T8D.4 **[to do]** | Enter the actual fees in Library Settings | Desk | Renew dialog shows the right fee |

## 9. Data migration (P1, runs in parallel)

| ID | Task | Files | Done when |
| --- | --- | --- | --- |
| T9.1 **[to do]** | Download Data Import templates for Library Member, Library Book, Book Copy, Book Loan | Desk › Data Import › Download Template | Templates shared with school |
| T9.2 **[to do]** | Import students first (IDs generate from admission no + year), then teachers, then parents (children rows reference student IDs) | Data Import | Spot check of 50 members passes |
| T9.3 **[to do]** | Import books, then copies (existing accession numbers kept) | Data Import | Counts match stock-take |
| T9.4 **[to do]** | Import open loans (status Issued) on go-live day; old returned loans with return_date | Data Import | Due dates and fines correct |

## 10. Testing, deployment, training (all phases)

| ID | Task | Done when |
| --- | --- | --- |
| T10.1 **[code included]** | Unit tests `tests/test_rules.py`, integration tests `tests/test_circulation.py` | `bench run-tests --app btmhss_library` green |
| T10.2 **[to do]** | UAT sheet from SRS acceptance criteria, signed by librarian | Signed |
| T10.3 **[to do]** | Production deploy: `bench setup production`, scheduler enabled, backups, monitoring | Live |
| T10.4 **[to do]** | Training: librarian (desk, catalogue, fines), admin (settings, waivers), management (reports) | Staff work unaided |

---

## Open policy decisions (affect code defaults)

1. Teacher/Public numbers restart each year? → `reset_sequence_yearly` (default off).
2. Second parent ID → implemented as `P125/2026-2`.
3. Renewal period starts from old due date or renewal date → `renewal_period_from`.
4. Max renewals → `max_renewals` (default 1).
5. Block borrowing for unpaid fines → `block_borrowing_fine_above` (default 0 = off).
6. Teacher loan limit → `max_books_teacher` (default 2).
7. Lost-book charge → entered per case in **Mark Lost**.
