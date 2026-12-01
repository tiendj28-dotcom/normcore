"""NORM-98: cấu hình định dạng số, tiền, ngày theo Việt Nam (NFR-LOC-001, H-05).

Chỉ đổi cấu hình hiển thị của site. Không đổi độ chính xác lưu (ASM-NORM98-02): không đặt
`currency_precision`, không bật `use_number_format_from_currency`, không đổi `rounding_method`.
"""

import frappe

SYSTEM_SETTINGS = {
	"number_format": "#.###,##",
	"date_format": "dd/mm/yyyy",
	"currency": "VND",
	"currency_precision": "",
	"use_number_format_from_currency": 0,
}
CURRENCY_VND = {
	"enabled": 1,
	"symbol": "đ",
	"symbol_on_right": 1,
	"number_format": "#.###",
}


def ensure_currency() -> None:
	"""Tạo hoặc cập nhật Currency VND theo CURRENCY_VND."""
	if frappe.db.exists("Currency", "VND"):
		doc = frappe.get_doc("Currency", "VND")
		doc.update(CURRENCY_VND)
	else:
		doc = frappe.get_doc(
			{
				"doctype": "Currency",
				"currency_name": "VND",
				"fraction": "Hào",
				"fraction_units": 10,
				**CURRENCY_VND,
			}
		)
	doc.flags.ignore_permissions = True
	doc.save()


def apply() -> None:
	"""Đặt System Settings và Currency VND. Chạy lại an toàn."""
	ensure_currency()
	ss = frappe.get_single("System Settings")
	ss.update(SYSTEM_SETTINGS)
	ss.flags.ignore_permissions = True
	# Site mới cài (after_install) chưa có language, time_zone: trình hướng dẫn thiết lập đặt sau.
	ss.flags.ignore_mandatory = True
	ss.save()
	frappe.clear_cache()
