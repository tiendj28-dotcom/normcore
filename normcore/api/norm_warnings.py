"""Cảnh báo trước khi xác nhận, khóa bộ định mức (NORM-115 T07; G34, ASM-NORM115-14, -17).

Đọc kết quả của `norm.get_norm_set` (không sửa `api/norm.py`, tệp được canh bởi test của FEAT-014/025/038).
Logic thuần ở `normcore/norm/validation.py::lock_warnings`.
"""

import frappe
from frappe import _

from normcore.api import norm, norm_allowance
from normcore.norm import validation


@frappe.whitelist()
def get_lock_warnings(norm_set):
	"""Dòng thiếu đơn giá và bước chưa có dòng nguồn lực; không chặn (ASM-NORM115-14). Quyền đọc như get_norm_set."""
	data = norm_allowance.apply_costs(norm.get_norm_set(norm_set))  # kiểm quyền đọc ở đây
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
					"missing_price": (line.get("cost") or {}).get("missing") == no_price
					or (validation.is_per_case(line) and bool((line.get("cost") or {}).get("missing"))),
					"is_excluded": bool(line.get("is_excluded")),
					"labor_basis": line.get("labor_basis"),
					"allowance_role": line.get("allowance_role"),
				}
			)
	return {
		**validation.lock_warnings(rows, data["steps"]),
		"not_ready": [
			_(x)
			for x in validation.readiness_blockers(rows, data["doc"].get("needs_update"))
			+ validation.allowance_blockers(rows, data["allowance"]["allowance_class"])
		],
	}
