from . import __version__ as app_version

app_name = "zatca_with_cleartax"
app_title = "Zatca With Cleartax"
app_publisher = "Jawahr"
app_description = "This app used to integeration with zatca using cleartax portal and api\'s"
app_email = "support@jawahr.com"
app_license = "MIT"

# Includes in <head>
# ------------------

# include js, css files in header of desk.html
# app_include_css = "/assets/zatca_with_cleartax/css/zatca_with_cleartax.css"
# app_include_js = "/assets/zatca_with_cleartax/js/zatca_with_cleartax.js"

# include js, css files in header of web template
# web_include_css = "/assets/zatca_with_cleartax/css/zatca_with_cleartax.css"
# web_include_js = "/assets/zatca_with_cleartax/js/zatca_with_cleartax.js"

# include custom scss in every website theme (without file extension ".scss")
# website_theme_scss = "zatca_with_cleartax/public/scss/website"

# include js, css files in header of web form
# webform_include_js = {"doctype": "public/js/doctype.js"}
# webform_include_css = {"doctype": "public/css/doctype.css"}

# include js in page
# page_js = {"page" : "public/js/file.js"}

# include js in doctype views
# doctype_js = {"doctype" : "public/js/doctype.js"}
# doctype_list_js = {"doctype" : "public/js/doctype_list.js"}
# doctype_tree_js = {"doctype" : "public/js/doctype_tree.js"}
# doctype_calendar_js = {"doctype" : "public/js/doctype_calendar.js"}

# Home Pages
# ----------

# application home page (will override Website Settings)
# home_page = "login"

# website user home page (by Role)
# role_home_page = {
#	"Role": "home_page"
# }

# Generators
# ----------

# automatically create page for each record of this doctype
# website_generators = ["Web Page"]

# Jinja
# ----------

# add methods and filters to jinja environment
# jinja = {
#	"methods": "zatca_with_cleartax.utils.jinja_methods",
#	"filters": "zatca_with_cleartax.utils.jinja_filters"
# }

# Installation
# ------------

# before_install = "zatca_with_cleartax.install.before_install"
# after_install = "zatca_with_cleartax.install.after_install"

# Uninstallation
# ------------

# before_uninstall = "zatca_with_cleartax.uninstall.before_uninstall"
# after_uninstall = "zatca_with_cleartax.uninstall.after_uninstall"

# Desk Notifications
# ------------------
# See frappe.core.notifications.get_notification_config

# notification_config = "zatca_with_cleartax.notifications.get_notification_config"

# Permissions
# -----------
# Permissions evaluated in scripted ways

# permission_query_conditions = {
#	"Event": "frappe.desk.doctype.event.event.get_permission_query_conditions",
# }
#
# has_permission = {
#	"Event": "frappe.desk.doctype.event.event.has_permission",
# }

# DocType Class
# ---------------
# Override standard doctype classes

# override_doctype_class = {
#	"ToDo": "custom_app.overrides.CustomToDo"
# }
doctype_js = {
	"Sales Invoice" : "public/js/sales_invoice.js",
}
# Document Events
# ---------------
# Hook on document methods and events
doc_events = {
	"Sales Invoice": {
		"on_submit": [
			"zatca_with_cleartax.hook.e_invoicing.sync",
		],
    },
	"Address": {
		"before_save": [
			"zatca_with_cleartax.hook.address.before_save",
		],
    }
}

# Scheduled Tasks
# ---------------

# scheduler_events = {
#	"all": [
#		"zatca_with_cleartax.tasks.all"
#	],
#	"daily": [
#		"zatca_with_cleartax.tasks.daily"
#	],
#	"hourly": [
#		"zatca_with_cleartax.tasks.hourly"
#	],
#	"weekly": [
#		"zatca_with_cleartax.tasks.weekly"
#	],
#	"monthly": [
#		"zatca_with_cleartax.tasks.monthly"
#	],
# }

# Testing
# -------

# before_tests = "zatca_with_cleartax.install.before_tests"

# Overriding Methods
# ------------------------------
#
# override_whitelisted_methods = {
#	"frappe.desk.doctype.event.event.get_events": "zatca_with_cleartax.event.get_events"
# }
#
# each overriding function accepts a `data` argument;
# generated from the base implementation of the doctype dashboard,
# along with any modifications made in other Frappe apps
# override_doctype_dashboards = {
#	"Task": "zatca_with_cleartax.task.get_dashboard_data"
# }

# exempt linked doctypes from being automatically cancelled
#
# auto_cancel_exempted_doctypes = ["Auto Repeat"]

# Ignore links to specified DocTypes when deleting documents
# -----------------------------------------------------------

# ignore_links_on_delete = ["Communication", "ToDo"]

# Request Events
# ----------------
# before_request = ["zatca_with_cleartax.utils.before_request"]
# after_request = ["zatca_with_cleartax.utils.after_request"]

# Job Events
# ----------
# before_job = ["zatca_with_cleartax.utils.before_job"]
# after_job = ["zatca_with_cleartax.utils.after_job"]

# User Data Protection
# --------------------

# user_data_fields = [
#	{
#		"doctype": "{doctype_1}",
#		"filter_by": "{filter_by}",
#		"redact_fields": ["{field_1}", "{field_2}"],
#		"partial": 1,
#	},
#	{
#		"doctype": "{doctype_2}",
#		"filter_by": "{filter_by}",
#		"partial": 1,
#	},
#	{
#		"doctype": "{doctype_3}",
#		"strict": False,
#	},
#	{
#		"doctype": "{doctype_4}"
#	}
# ]

# Authentication and authorization
# --------------------------------

# auth_hooks = [
#	"zatca_with_cleartax.auth.validate"
# ]
