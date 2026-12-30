"""Trang /normcore/home (tên cũ /nc): giao diện theo vai trò (NORM-114, AMD-NORM114-01, -02)."""

import json
from urllib.parse import quote

import frappe

from normcore.api import nc_portal

no_cache = 1

HOME_PATH = "/normcore/home"  # khai báo ở hooks.website_route_rules
OLD_PATH = "/nc"


def _login_url():
	"""Đăng nhập xong quay lại đúng địa chỉ đã mở: hai đường dẫn cố định, kèm `mo` (bản ghi mở từ email) nếu có."""
	request = getattr(frappe.local, "request", None)
	path = (getattr(request, "path", None) or "").rstrip("/")
	url = "/login?redirect-to=" + (HOME_PATH if path == HOME_PATH else OLD_PATH)
	record = (getattr(request, "args", None) or {}).get("mo")
	# mã hóa hai lần: một cho `mo`, một cho `redirect-to`
	return url + (quote("?mo=" + quote(str(record), safe=""), safe="") if record else "")


def get_context(context):
	if frappe.session.user == "Guest":
		frappe.local.flags.redirect_location = _login_url()
		raise frappe.Redirect
	context.no_cache = 1
	context.no_breadcrumbs = True
	context.csrf_token = frappe.sessions.get_csrf_token()
	context.nc_boot = json.dumps(
		{"boot": nc_portal.get_boot(), "csrf_token": context.csrf_token, "messages": _messages()},
		ensure_ascii=False,
	).replace("</", "<\\/")
	return context


def _messages():
	"""Bản dịch cho chuỗi giao diện /nc: chỉ khóa có trong translations/vi.d/NORM-114.csv (ASM-NORM114-05)."""
	import csv
	import os

	path = frappe.get_app_path("normcore", "translations", "vi.d", "NORM-114.csv")
	if not os.path.exists(path):
		return {}
	with open(path, encoding="utf-8", newline="") as f:
		return {row[0]: row[1] for row in csv.reader(f) if len(row) >= 2 and row[0]}
