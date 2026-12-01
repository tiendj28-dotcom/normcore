"""NORM-103 (ASM-NORM103-02): bộ định mức "Đã thay thế" không còn cờ "Cần cập nhật". Chạy lại không đổi gì thêm."""

import frappe


def execute():
	frappe.db.sql(
		"UPDATE `tabNC Norm Set` SET needs_update = 0 WHERE status = 'Đã thay thế' AND needs_update = 1"
	)
