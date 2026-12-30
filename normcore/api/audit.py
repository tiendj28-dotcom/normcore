"""Tra cứu sổ sự kiện (FR-AUD-003, UC-018)."""

import frappe
from frappe import _
from frappe.utils import add_days, getdate

from normcore.core.audit_labels import event_label

FIELDS = [
	"name",
	"event_time",
	"user",
	"event_type",
	"ref_doctype",
	"ref_name",
	"from_state",
	"to_state",
	"before_value",
	"detail",
]
MAX_LIMIT = 1000


def _filters(ref_doctype, ref_name, user, from_time, to_time, event_type=None):
	filters = []
	for key, value in (
		("ref_doctype", ref_doctype),
		("ref_name", ref_name),
		("user", user),
		("event_type", event_type),
	):
		if value:
			filters.append([key, "=", value])
	if from_time:
		filters.append(["event_time", ">=", from_time])
	if to_time:
		if len(str(to_time).strip()) <= 10:  # chỉ có ngày: lấy trọn ngày đó
			filters.append(["event_time", "<", add_days(getdate(to_time), 1)])
		else:
			filters.append(["event_time", "<=", to_time])
	return filters


def _require_read():
	if not frappe.has_permission("NC Audit Event", "read"):
		frappe.throw(_("Không có quyền xem nhật ký"), frappe.PermissionError)


@frappe.whitelist()
def get_events(
	ref_doctype=None,
	ref_name=None,
	user=None,
	from_time=None,
	to_time=None,
	limit=200,
	order="asc",
	start=0,
	event_type=None,
):
	_require_read()
	order = (order or "asc").lower()
	if order not in ("asc", "desc"):
		frappe.throw(_("Thứ tự phải là asc hoặc desc"), frappe.ValidationError)
	start = int(start or 0)
	if start < 0:
		frappe.throw(_("Vị trí bắt đầu phải từ 0"), frappe.ValidationError)
	limit = max(1, min(int(limit or 200), MAX_LIMIT))
	rows = frappe.get_list(
		"NC Audit Event",
		filters=_filters(ref_doctype, ref_name, user, from_time, to_time, event_type),
		fields=FIELDS,
		order_by=f"event_time {order}, creation {order}",
		limit_start=start,
		limit_page_length=limit,
	)
	for row in rows:
		row["event_label"] = event_label(row)
	return rows


@frappe.whitelist()
def count_events(ref_doctype=None, ref_name=None, user=None, from_time=None, to_time=None, event_type=None):
	_require_read()
	return frappe.db.count(
		"NC Audit Event", _filters(ref_doctype, ref_name, user, from_time, to_time, event_type)
	)
