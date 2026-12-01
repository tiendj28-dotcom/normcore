"""NORM-99 (H-04, NFR-USE-001): ngôn ngữ hệ thống tiếng Việt cho site, trang khách và tiêu đề tab đăng nhập.

Cấu hình site, không có logic giá. Phụ thuộc frappe, test tích hợp ở test_site_locale.py.
"""

import frappe
from frappe import _

SITE_LANGUAGE = "vi"
APP_NAME = "Normcore"
_LOGIN_PATHS = ("login", "update-password")


def ensure_site_language() -> dict:
	"""Đặt ngôn ngữ hệ thống tiếng Việt. Trả {"language": (cũ, mới), "app_name": (cũ, mới)} để ghi log. Chạy lại không đổi thêm."""
	lang = frappe.db.get_value("Language", SITE_LANGUAGE, ["name", "enabled"], as_dict=True)
	if not lang:
		frappe.throw(_("Thiếu ngôn ngữ vi trên site"))
	if not lang.enabled:
		frappe.db.set_value("Language", SITE_LANGUAGE, "enabled", 1)

	old_lang = frappe.db.get_single_value("System Settings", "language")
	if old_lang != SITE_LANGUAGE:
		frappe.db.set_single_value("System Settings", "language", SITE_LANGUAGE)
	frappe.translate.set_default_language(SITE_LANGUAGE)

	# Frappe cài sẵn app_name = "Frappe" ở cả hai nơi; coi "Frappe" như chưa đặt (ASM-NORM99-03). Có tên khác thì giữ.
	old_name = frappe.db.get_single_value("System Settings", "app_name")
	new_name = old_name
	for doctype in ("System Settings", "Website Settings"):
		current = frappe.db.get_single_value(doctype, "app_name")
		if not current or current == "Frappe":
			frappe.db.set_single_value(doctype, "app_name", APP_NAME)
			if doctype == "System Settings":
				new_name = APP_NAME

	frappe.cache.delete_value("system_settings")
	frappe.clear_cache()
	return {"language": (old_lang, SITE_LANGUAGE), "app_name": (old_name, new_name)}


def guest_language():
	"""before_request: khách chưa tự chọn ngôn ngữ thì dùng ngôn ngữ hệ thống, không theo Accept-Language."""
	try:
		request = getattr(frappe.local, "request", None)
		if request is None or request.method == "OPTIONS" or frappe.session.user != "Guest":
			return
		if frappe.form_dict.get("_lang"):
			return
		cookie = request.cookies.get("preferred_language")
		if cookie and (cookie in set(frappe.translate.get_all_languages() or [])):
			return
		frappe.local.lang = frappe.get_system_settings("language") or frappe.db.get_default("lang") or "en"
	except Exception:
		frappe.log_error(title="NORM-99 guest_language")


def translate_login_title(context):
	"""update_website_context: Frappe in <title> không qua _(); dịch tiêu đề trang đăng nhập, đặt lại mật khẩu."""
	path = (context.get("path") or "").strip("/")
	if path in _LOGIN_PATHS and context.get("title"):
		context["title"] = _(context["title"])
	return context
