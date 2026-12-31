"""FEAT-040 (FR-NORM-026): dòng định mức có từ trước tính theo thời gian. Chạy lại không đổi gì thêm."""

import frappe


def execute():
	frappe.db.sql(
		"UPDATE `tabNC Norm Line` SET labor_basis = 'TIME' WHERE labor_basis IS NULL OR labor_basis = ''"
	)
