"""Trang /nc: ứng dụng giao diện theo vai trò (NORM-114, AMD-NORM114-01)."""

import json

import frappe

from normcore.api import nc_portal

no_cache = 1


def get_context(context):
	if frappe.session.user == "Guest":
		frappe.local.flags.redirect_location = "/login?redirect-to=/nc"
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
