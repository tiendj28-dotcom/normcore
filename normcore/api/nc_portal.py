"""Khởi động bề mặt /nc (NORM-114, AMD-NORM114-01). Chỉ đọc: người dùng, vai trò, các vai được mở."""

import frappe
from frappe import _

from normcore.core import permissions as scope
from normcore.core.nc_personas import (
	PERSONAS,
	extra_screens,
	is_read_only,
	persona_cards,
	visible_personas,
)

PROCEDURE = "NC Clinical Procedure"


@frappe.whitelist()
def get_boot():
	user = frappe.session.user
	if user == "Guest":
		frappe.throw(_("Bạn cần đăng nhập"), frappe.PermissionError)
	roles = [r for r in frappe.get_roles(user) if r.startswith("NC ")]
	is_admin = user == "Administrator" or "System Manager" in frappe.get_roles(user)
	personas = visible_personas(roles, is_admin)
	departments = scope.readable_departments(PROCEDURE) or []
	return {
		"user": user,
		"full_name": frappe.utils.get_fullname(user),
		"roles": roles,
		"personas": [
			{k: p[k] for k in ("key", "label", "home", "nav", "subnav", "view_only") if k in p}
			for p in personas
		],
		"persona_cards": persona_cards(personas),
		"screens": extra_screens(personas, _may_open, lambda dt: bool(frappe.has_permission(dt, "write"))),
		"departments": sorted(departments),
		"read_only": is_read_only(roles) and not is_admin,
		"is_admin": is_admin,
	}


def _may_open(kind, name):
	"""Đúng điều kiện Desk dùng để cho mở trang, báo cáo, danh sách."""
	if kind == "DocType":
		return bool(frappe.has_permission(name, "read"))
	return bool(frappe.db.exists(kind, name)) and bool(frappe.get_doc(kind, name).is_permitted())


SEARCH = (
	# (nhãn nhóm, DocType, trường tên trên chính DocType, trường trạng thái, tìm theo tên dịch vụ)
	("Quy trình", "NC Clinical Procedure", None, "workflow_state", True),
	("Dịch vụ", "NC Technical Service", "service_name", None, False),
	("Bộ định mức", "NC Norm Set", None, "status", True),
	("Lần tính giá", "NC Costing Run", "title", "status", False),
	("Phương án giá", "NC Price Proposal", "title", "workflow_state", False),
	("Văn bản", "NC Legal Document", "title", "validity_status", False),
)
SEARCH_LIMIT = 6


@frappe.whitelist()
def search(txt):
	"""Tìm chung của /nc theo mã hoặc tên (NORM-115 T9). `frappe.get_list` lọc theo quyền và phạm vi khoa."""
	txt = (txt or "").strip()
	if len(txt) < 2:
		return []
	like = f"%{txt}%"
	services = {}
	if frappe.has_permission("NC Technical Service", "read"):
		services = dict(
			frappe.get_list(
				"NC Technical Service",
				filters={"service_name": ["like", like]},
				fields=["name", "service_name"],
				limit_page_length=100,
				as_list=True,
			)
		)
	out = []
	for label, doctype, title, state, by_service in SEARCH:
		if not frappe.has_permission(doctype, "read"):
			continue
		clauses = [["name", "like", like]]
		if title:
			clauses.append([title, "like", like])
		if by_service and services:
			clauses.append(["technical_service", "in", list(services)])
		fields = ["name", *[f for f in (title, state, "technical_service" if by_service else None) if f]]
		rows = frappe.get_list(
			doctype,
			or_filters=clauses,
			fields=fields,
			order_by="modified desc",
			limit_page_length=SEARCH_LIMIT,
		)
		if by_service:
			names = {
				r.name: r.service_name
				for r in frappe.get_all(
					"NC Technical Service",
					{"name": ["in", [r.technical_service for r in rows] or [""]]},
					["name", "service_name"],
				)
			}
		if rows:
			out.append(
				{
					"label": label,
					"doctype": doctype,
					"rows": [
						{
							"name": r.name,
							"title": names.get(r.technical_service) if by_service else r.get(title),
							"state": r.get(state) if state else None,
						}
						for r in rows
					],
				}
			)
	return out


@frappe.whitelist()
def get_inbox():
	"""Chuông /nc: việc chờ và 20 thông báo gần nhất của chính người gọi (NORM-115 T9, G11)."""
	from normcore.api import nc_data
	from normcore.core import notify

	user = frappe.session.user
	if user == "Guest":
		frappe.throw(_("Bạn cần đăng nhập"), frappe.PermissionError)
	mine = {"for_user": user, "document_type": ["like", "NC %"]}
	assigned = nc_data.my_assignments()
	notifications = frappe.get_all(
		"Notification Log",
		mine,
		["name", "subject", "document_type", "document_name", "read", "creation"],
		order_by="creation desc",
		limit_page_length=20,
	)
	states = _states(
		[(t["reference_type"], t["reference_name"]) for t in assigned]
		+ [(n.document_type, n.document_name) for n in notifications]
	)
	for t in assigned:
		t["state"] = states.get((t["reference_type"], t["reference_name"]))
	for n in notifications:
		n["state"] = states.get((n.document_type, n.document_name))
	pending = notify.pending_for(user)
	unread = frappe.get_all(
		"Notification Log",
		{**mine, "read": 0},
		["name", "document_type", "document_name"],
		limit_page_length=0,
	)
	# YC-40: một bản ghi vừa chờ xử lý vừa có thông báo chưa đọc chỉ đếm một lần
	records = {(p["doctype"], p["name"]) for p in pending}
	records |= {(n.document_type, n.document_name or n.name) for n in unread}
	return {
		"assigned": assigned,
		"pending": pending,
		"unread": len(unread),
		"count": len(records),
		"notifications": notifications,
	}


def _states(records):
	"""{(DocType, tên): trạng thái hiện tại} của bản ghi có luồng duyệt mà người gọi đọc được (NORM-116 YC-03):
	chuông mở đúng màn của người đang phải xử lý."""
	by_type = {}
	for doctype, name in records:
		if doctype and name:
			by_type.setdefault(doctype, set()).add(name)
	out = {}
	for doctype, names in by_type.items():
		if not frappe.db.exists("DocType", doctype) or not frappe.get_meta(doctype).has_field(
			"workflow_state"
		):
			continue
		if not frappe.has_permission(doctype, "read"):
			continue
		rows = frappe.get_list(
			doctype, {"name": ["in", list(names)]}, ["name", "workflow_state"], limit_page_length=0
		)
		out.update({(doctype, r.name): r.workflow_state for r in rows})
	return out


@frappe.whitelist()
def mark_read(names):
	"""Đánh dấu đã đọc thông báo của chính người gọi; tên của người khác bị bỏ qua."""
	names = frappe.parse_json(names) or []
	mine = frappe.get_all(
		"Notification Log",
		{"name": ["in", list(names) or [""]], "for_user": frappe.session.user},
		pluck="name",
	)
	for name in mine:
		frappe.db.set_value("Notification Log", name, "read", 1, update_modified=False)
	return len(mine)
