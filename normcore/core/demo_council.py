"""NORM-110: trỏ NC Settings.council_secretary tới thư ký hội đồng demo (idempotent, không tạo user)."""

import frappe

DEMO_SECRETARY = "thuky.hd@anbinh.demo"
COUNCIL_ROLE = "NC Council Member"
_REPLACEABLE = (None, "", "Administrator")


def ensure_demo_council_secretary(user: str = DEMO_SECRETARY) -> dict:
	"""Trả {"status", "old", "new"}. Không ném lỗi để không làm hỏng migrate."""
	old = frappe.db.get_single_value("NC Settings", "council_secretary")

	def res(status):
		return {
			"status": status,
			"old": old,
			"new": frappe.db.get_single_value("NC Settings", "council_secretary"),
		}

	if not frappe.db.exists("User", user):
		return res("no_user")
	if not frappe.db.get_value("User", user, "enabled"):
		return res("user_disabled")
	has_role = COUNCIL_ROLE in frappe.get_roles(user)
	if old == user and has_role:
		return res("already_set")
	if old not in _REPLACEABLE and old != user:
		return res("kept_existing")
	if not has_role:
		frappe.get_doc("User", user).add_roles(COUNCIL_ROLE)
	settings = frappe.get_single("NC Settings")
	settings.council_secretary = user
	settings.save(ignore_permissions=True)
	return res("set")
