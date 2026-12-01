"""NORM-101 (ISSUE-08/YC-10): đánh dấu đã đọc các thông báo "chờ …" của chứng từ đã qua bước đó.

Chỉ đụng thông báo khớp đúng mẫu tiêu đề của luồng duyệt (`core.notify_stale.waiting_state`); không đổi
`modified`, không xóa. Chạy lại không đóng thêm gì. Trả số đã đóng.
"""

import frappe

from normcore.core import notify_stale as ns


def execute():
	logs = frappe.get_all(
		"Notification Log",
		{"type": "Alert", "read": 0, "document_type": ["in", list(ns.DOCTYPES)]},
		["name", "for_user", "document_type", "document_name", "subject"],
	)
	todo = [(log, ns.waiting_state(log.document_type, log.document_name, log.subject)) for log in logs]
	todo = [(log, w) for log, w in todo if w]
	states = {}
	for dt in ns.DOCTYPES:
		names = sorted({log.document_name for log, _ in todo if log.document_type == dt})
		if names:
			states[dt] = dict(
				frappe.get_all(dt, {"name": ["in", names]}, ["name", "workflow_state"], as_list=True)
			)
	confirmed = set(
		frappe.get_all(
			"NC Proposal Dept Confirmation",
			{"parenttype": ns.PROPOSAL, "confirmed_by": ["is", "set"]},
			["parent", "confirmed_by"],
			as_list=True,
		)
	)
	closed = 0
	for log, waiting in todo:
		by_name = states.get(log.document_type, {})
		exists = log.document_name in by_name
		is_conf = (log.document_name, log.for_user) in confirmed
		if ns.is_stale(waiting, by_name.get(log.document_name), exists, is_conf):
			frappe.db.set_value("Notification Log", log.name, "read", 1, update_modified=False)
			closed += 1
	frappe.logger("normcore").info(f"NORM-101: đã đóng {closed} thông báo 'chờ …' cũ")
	return closed
