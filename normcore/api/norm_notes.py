"""Thông tin kèm bộ định mức cho /nc (NORM-115 T62): lý do trả lại, tên người xác nhận, người khóa, kế hoạch chất
lượng của hệ thống. Chỉ đọc; tách khỏi `api/norm.py` (ASM-NORM115-16)."""

import frappe
from frappe.utils import strip_html

from normcore.api import norm


@frappe.whitelist()
def get_notes(norm_set):
	"""Desk hiện các ghi chú này ở dòng thời gian của form NC Norm Set."""
	ns = norm._load(norm_set)  # kiểm quyền đọc
	rows = frappe.get_all(
		"Comment",
		{"reference_doctype": norm.NS, "reference_name": ns.name, "comment_type": "Info"},
		["owner", "creation", "content"],
		order_by="creation desc",
		limit_page_length=20,
	)
	users = {r.owner for r in rows} | {x.confirmed_by for x in ns.lines} | {ns.locked_by}
	return {
		"notes": [
			{
				"by": frappe.utils.get_fullname(r.owner),
				"at": str(r.creation),
				"text": strip_html((r.content or "").replace("<br>", "\n")),
			}
			for r in rows
		],
		"names": {u: frappe.utils.get_fullname(u) for u in users if u},
		"qc_plan": frappe.db.get_value("NC QC Plan", {"test_system": ns.test_system})
		if ns.test_system
		else None,
	}
