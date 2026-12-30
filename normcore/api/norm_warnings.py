"""Cảnh báo trước khi xác nhận, khóa bộ định mức (NORM-115 T07; G34, ASM-NORM115-14, -17).

Đọc kết quả của `norm.get_norm_set` (không sửa `api/norm.py`, tệp được canh bởi test của FEAT-014/025/038).
Logic thuần ở `normcore/norm/validation.py::lock_warnings`.
"""

import frappe
from frappe import _

from normcore.api import norm
from normcore.norm import validation


@frappe.whitelist()
def get_lock_warnings(norm_set):
	"""Dòng thiếu đơn giá và bước chưa có dòng nguồn lực; không chặn (ASM-NORM115-14). Quyền đọc như get_norm_set."""
	data = norm.get_norm_set(norm_set)  # kiểm quyền đọc ở đây
	no_price = _(norm.NO_PRICE)
	rows = []
	for group in data["groups"]:
		if group.get("removed"):
			continue
		for line in group["lines"]:
			rows.append(
				{
					"line_id": line["line_id"],
					"item_label": line.get("resource_label") or line.get("resource_text") or line["line_id"],
					"step_id": line.get("step_id"),
					"missing_price": (line.get("cost") or {}).get("missing") == no_price,
					"is_excluded": bool(line.get("is_excluded")),
				}
			)
	return {
		**validation.lock_warnings(rows, data["steps"]),
		"not_ready": [_(x) for x in validation.readiness_blockers(rows, data["doc"].get("needs_update"))],
	}
