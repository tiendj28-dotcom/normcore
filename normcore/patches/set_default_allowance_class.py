"""FEAT-040 (FR-SVC-015): dịch vụ đang có hưởng phụ cấp theo phân loại phẫu thuật, thủ thuật của danh mục."""

import frappe

from normcore.costing import allowance


def execute():
	frappe.db.sql(
		"""UPDATE `tabNC Technical Service` SET allowance_class = pttt_class
		WHERE (allowance_class IS NULL OR allowance_class = '') AND pttt_class IN %(classes)s""",
		{"classes": allowance.CLASSES},
	)
