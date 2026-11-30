### BTMHSS Library

Frappe app for the library of Bafakhy Thangal Memorial HSS, Thurayur: membership (5 categories with automatic IDs), catalogue, issue/return, fines, renewals, email reminders, member portal and reports.

### Installation

```bash
cd $PATH_TO_YOUR_BENCH
bench get-app https://github.com/zoul-one/btmhss_library --branch main
bench --site <site> install-app btmhss_library
bench --site <site> enable-scheduler
```

Then configure an outgoing **Email Account** and review **Library Settings**.

### Navigation

- **Apps screen**: a *BTMHSS Library* tile with the app logo, visible to library staff (Librarian, Library Administrator, Library Management, System Manager).
- **Dock**: a *Library* entry on the left rail.
- **Sidebar** (`/desk/btmhss-library`): Library Desk, Book Loans, Members, Books, Book Copies, then Circulation, Fines, Membership, Reports and Setup sections.

After pulling, run `bench --site <site> migrate` and `bench build --app btmhss_library` so the sidebar, dock and logo load.

### Where things are

| Path | What |
| --- | --- |
| `btmhss_library/utils.py` | SRS rules: due date (Day 14), Day 13 reminder, ₹5/day fine, 365-day validity, borrow checks |
| `btmhss_library/btmhss_library/doctype/` | 13 DocTypes |
| `btmhss_library/tasks.py` | 00:30 fines/expiry, 08:00 reminders and renewal alerts |
| `btmhss_library/notifications.py` | Email templates for the 8 SRS events |
| `btmhss_library/api.py` | Desk issue/return, portal, catalogue search, dashboard stats |
| `btmhss_library/permissions.py` | Portal members see only their own records |
| `/app/library-desk` | Barcode issue/return screen |
| `btmhss_library/btmhss_library/report/` | 6 script reports |
| `/library` | Member portal |
| `btmhss_library/btmhss_library/sidebar/` and `btmhss_library/dock/` | Sidebar and left-rail entry |
| `btmhss_library/public/images/btmhss_library_logo.svg` | App logo |
| `TASKS.md` | Development task list with status |

### Tests

```bash
bench --site <test-site> set-config allow_tests true
bench --site <test-site> run-tests --app btmhss_library
```

### Contributing

This app uses `pre-commit` for code formatting and linting. Please [install pre-commit](https://pre-commit.com/#installation) and enable it for this repository:

```bash
cd apps/btmhss_library
pre-commit install
```

### License

mit
