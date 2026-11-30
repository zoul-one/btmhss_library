app_name = "btmhss_library"
app_title = "BTMHSS Library"
app_publisher = "Zoul Technologies Pvt Ltd"
app_description = "frappe app for manage library of BTMHSS"
app_email = "sales@zoul.one"
app_license = "mit"

# Apps
# ------------------

# required_apps = []

# Each item in the list will be shown as an app in the apps page
app_logo_url = "/assets/btmhss_library/images/btmhss_library_logo.svg"
app_home = "/desk/btmhss-library"

add_to_apps_screen = [
	{
		"name": "btmhss_library",
		"logo": app_logo_url,
		"title": "BTMHSS Library",
		"route": app_home,
		"has_permission": "btmhss_library.permissions.has_app_permission",
	}
]

# The dock, the rail down the left of the desk, is a document rather than a hook. Author it in
# Manage Dock on a developer-mode site and press Export to App, and it is written to
# `btmhss_library/dock/btmhss_library/btmhss_library.json` for git to carry. An app that ships none has no
# rail: its sidebar gets a switcher in the header instead.
#
# A companion app, one that extends a host app rather than standing on its own, says so with
# `mount_on` on that same record, and its entries are appended to the host's rail. Mounting keeps
# the companion off the apps screen, so it takes precedence over any add_to_apps_screen above.

# Includes in <head>
# ------------------

# include js, css files in header of desk.html
# app_include_css = "/assets/btmhss_library/css/btmhss_library.css"
# app_include_js = "/assets/btmhss_library/js/btmhss_library.js"

# include js, css files in header of web template
# web_include_css = "/assets/btmhss_library/css/btmhss_library.css"
# web_include_js = "/assets/btmhss_library/js/btmhss_library.js"

# include custom scss in every website theme (without file extension ".scss")
# website_theme_scss = "btmhss_library/public/scss/website"

# include js, css files in header of web form
# webform_include_js = {"doctype": "public/js/doctype.js"}
# webform_include_css = {"doctype": "public/css/doctype.css"}

# include js in page
# page_js = {"page" : "public/js/file.js"}

# include js in doctype views
# doctype_js = {"doctype" : "public/js/doctype.js"}
# doctype_list_js = {"doctype" : "public/js/doctype_list.js"}
# doctype_kanban_js = {"doctype" : "public/js/doctype_kanban.js"}
# doctype_tree_js = {"doctype" : "public/js/doctype_tree.js"}
# doctype_calendar_js = {"doctype" : "public/js/doctype_calendar.js"}

# Svg Icons
# ------------------
# include app icons in desk
# app_include_icons = "btmhss_library/public/icons.svg"

# Home Pages
# ----------

# application home page (will override Website Settings)
# home_page = "login"

# website user home page (by Role)
# role_home_page = {
# 	"Role": "home_page"
# }

# Generators
# ----------

# automatically create page for each record of this doctype
# website_generators = ["Web Page"]

# automatically load and sync documents of this doctype from downstream apps
# importable_doctypes = [doctype_1]

# Jinja
# ----------

# add methods and filters to jinja environment
# jinja = {
# 	"methods": "btmhss_library.utils.jinja_methods",
# 	"filters": "btmhss_library.utils.jinja_filters"
# }

# Installation
# ------------

# before_install = "btmhss_library.install.before_install"
# after_install = "btmhss_library.install.after_install"

# Uninstallation
# ------------

# before_uninstall = "btmhss_library.uninstall.before_uninstall"
# after_uninstall = "btmhss_library.uninstall.after_uninstall"

# Integration Setup
# ------------------
# To set up dependencies/integrations with other apps
# Name of the app being installed is passed as an argument

# before_app_install = "btmhss_library.utils.before_app_install"
# after_app_install = "btmhss_library.utils.after_app_install"

# Integration Cleanup
# -------------------
# To clean up dependencies/integrations with other apps
# Name of the app being uninstalled is passed as an argument

# before_app_uninstall = "btmhss_library.utils.before_app_uninstall"
# after_app_uninstall = "btmhss_library.utils.after_app_uninstall"

# Build
# ------------------
# To hook into the build process

# after_build = "btmhss_library.build.after_build"

# To hook into the build process of other apps
# The list of apps being built is passed as an argument

# after_app_build = "btmhss_library.build.after_app_build"

# Desk Notifications
# ------------------
# See frappe.core.notifications.get_notification_config

# notification_config = "btmhss_library.notifications.get_notification_config"

# Awesome Bar
# -----------
# Extra search results: list of dicts with label, description, route, index.
# route: ["List", "ToDo"], "/desk/docs/some/page", or "https://example.com"
# awesomebar_search = ["btmhss_library.search.awesomebar_results"]

# Permissions
# -----------
# Permissions evaluated in scripted ways

# permission_query_conditions = {
# 	"Event": "frappe.desk.doctype.event.event.get_permission_query_conditions",
# }
#
# has_permission = {
# 	"Event": "frappe.desk.doctype.event.event.has_permission",
# }

# Document Events
# ---------------
# Hook on document methods and events

# doc_events = {
# 	"*": {
# 		"on_update": "method",
# 		"on_cancel": "method",
# 		"on_trash": "method"
# 	}
# }

# Scheduled Tasks
# ---------------

# scheduler_events = {
# 	"all": [
# 		"btmhss_library.tasks.all"
# 	],
# 	"daily": [
# 		"btmhss_library.tasks.daily"
# 	],
# 	"hourly": [
# 		"btmhss_library.tasks.hourly"
# 	],
# 	"weekly": [
# 		"btmhss_library.tasks.weekly"
# 	],
# 	"monthly": [
# 		"btmhss_library.tasks.monthly"
# 	],
# }

# Testing
# -------

# before_tests = "btmhss_library.install.before_tests"

# Extend DocType Class
# ------------------------------
#
# Specify custom mixins to extend the standard doctype controller.
# extend_doctype_class = {
# 	"Task": "btmhss_library.custom.task.CustomTaskMixin"
# }

# Overriding Methods
# ------------------------------
#
# override_whitelisted_methods = {
# 	"frappe.desk.doctype.event.event.get_events": "btmhss_library.event.get_events"
# }
#
# each overriding function accepts a `data` argument;
# generated from the base implementation of the doctype dashboard,
# along with any modifications made in other Frappe apps
# override_doctype_dashboards = {
# 	"Task": "btmhss_library.task.get_dashboard_data"
# }

# exempt linked doctypes from being automatically cancelled
#
# auto_cancel_exempted_doctypes = ["Auto Repeat"]

# Ignore links to specified DocTypes when deleting documents
# -----------------------------------------------------------

# ignore_links_on_delete = ["Communication", "ToDo"]

# Request Events
# ----------------
# before_request = ["btmhss_library.utils.before_request"]
# after_request = ["btmhss_library.utils.after_request"]

# Job Events
# ----------
# before_job = ["btmhss_library.utils.before_job"]
# after_job = ["btmhss_library.utils.after_job"]

# User Data Protection
# --------------------

# user_data_fields = [
# 	{
# 		"doctype": "{doctype_1}",
# 		"filter_by": "{filter_by}",
# 		"redact_fields": ["{field_1}", "{field_2}"],
# 		"partial": 1,
# 	},
# 	{
# 		"doctype": "{doctype_2}",
# 		"filter_by": "{filter_by}",
# 		"partial": 1,
# 	},
# 	{
# 		"doctype": "{doctype_3}",
# 		"strict": False,
# 	},
# 	{
# 		"doctype": "{doctype_4}"
# 	}
# ]

# Authentication and authorization
# --------------------------------

# auth_hooks = [
# 	"btmhss_library.auth.validate"
# ]

# on_social_login = "btmhss_library.auth.on_social_login"

# Automatically update python controller files with type annotations for this app.
# export_python_type_annotations = True

# default_log_clearing_doctypes = {
# 	"Logging DocType Name": 30  # days to retain logs
# }

# Translation
# ------------
# List of apps whose translatable strings should be excluded from this app's translations.
# ignore_translatable_strings_from = []


# ---------------------------------------------------------------- BTMHSS Library
# Roles, default settings and book categories are created on install
after_install = "btmhss_library.setup.install.after_install"
after_migrate = "btmhss_library.setup.install.ensure_roles"

# Members who log in to the portal only ever see their own records
permission_query_conditions = {
	"Library Member": "btmhss_library.permissions.member_query",
	"Book Loan": "btmhss_library.permissions.loan_query",
	"Library Fine": "btmhss_library.permissions.fine_query",
	"Fine Payment": "btmhss_library.permissions.payment_query",
	"Renewal Request": "btmhss_library.permissions.renewal_query",
	"Membership Renewal": "btmhss_library.permissions.membership_renewal_query",
	"Book Reservation": "btmhss_library.permissions.reservation_query",
}
has_permission = {
	"Library Member": "btmhss_library.permissions.has_member_permission",
	"Book Loan": "btmhss_library.permissions.has_member_permission",
	"Library Fine": "btmhss_library.permissions.has_member_permission",
	"Fine Payment": "btmhss_library.permissions.has_member_permission",
	"Renewal Request": "btmhss_library.permissions.has_member_permission",
	"Membership Renewal": "btmhss_library.permissions.has_member_permission",
	"Book Reservation": "btmhss_library.permissions.has_member_permission",
}

# Daily jobs. Run `bench enable-scheduler` on the site.
scheduler_events = {
	"cron": {
		# 00:30 - fines, membership expiry
		"30 0 * * *": ["btmhss_library.tasks.daily_maintenance"],
		# 08:00 - Day 13 reminders, overdue notices, Day 364 renewal alerts
		"0 8 * * *": ["btmhss_library.tasks.daily_notifications"],
	}
}

# Portal: logged-in members land on /library (the Vue app in /frontend)
role_home_page = {"Library Member": "library"}
website_route_rules = [
	{"from_route": "/library/<path:app_path>", "to_route": "library"},
]

# Jinja helpers used by the "Membership Card" print format
jinja = {
	"methods": [
		"btmhss_library.utils.membership_qr_svg",
		"btmhss_library.utils.library_banner_data_uri",
	],
}
