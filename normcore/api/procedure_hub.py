"""API chỉ đọc cho "Danh sách quy trình" và "Việc của tôi" (AMD-QTKT-UI-02).

Mọi dòng lấy bằng `frappe.get_list` nên đã lọc theo quyền và phạm vi khoa của người gọi.
"""

import frappe
from frappe import _

from normcore.api import home
from normcore.api import procedure_workflow as workflow
from normcore.core import permissions as scope
from normcore.procedure import chain, listing

DT = "NC Clinical Procedure"
SERVICE = "NC Technical Service"
DEPARTMENT = "NC Department"
MAX_CARDS = 12


def _names(doctype, field):
	if not frappe.has_permission(doctype, "read"):
		return {}
	rows = frappe.get_list(doctype, fields=["name", field], limit_page_length=0)
	return {r["name"]: r[field] for r in rows}


def _page(rows, group, groups_of, names, start):
	try:
		return listing.page(rows, group or "all", groups_of, names, start)
	except ValueError:
		frappe.throw(_("Bộ lọc không hợp lệ"), frappe.ValidationError)


@frappe.whitelist()
def get_procedures(search=None, department=None, group="all", start=0):
	"""Danh sách quy trình kèm số lượng từng nhóm trạng thái."""
	frappe.has_permission(DT, "read", throw=True)
	services, departments = _names(SERVICE, "service_name"), _names(DEPARTMENT, "department_name")
	rows = frappe.get_list(
		DT,
		filters={"department": department} if department else {},
		fields=[
			"name",
			"technical_service",
			"department",
			"version_no",
			"workflow_state",
			"needs_review",
			"decision_no",
			"effective_date",
			"modified",
		],
		order_by="modified desc",
		limit_page_length=0,
	)
	found = []
	for row in rows:
		row["service_name"] = services.get(row["technical_service"]) or row["technical_service"]
		row["department_name"] = departments.get(row["department"]) or row["department"]
		if listing.matches(
			search, row["name"], row["technical_service"], row["service_name"], row["decision_no"]
		):
			found.append(row)
	out = _page(found, group, listing.procedure_groups, listing.PROCEDURE_GROUPS, start)
	waiting = {r["name"]: r["since"] for r in workflow.pending_for(frappe.session.user)}
	for row in out["rows"]:
		row["waiting_since"] = waiting.get(row["name"])
	used = {r["department"] for r in rows} | ({department} if department else set())
	out["departments"] = (
		[{"name": k, "department_name": v} for k, v in departments.items()]
		if department
		else [{"name": k, "department_name": departments.get(k) or k} for k in used]
	)
	out["departments"].sort(key=lambda d: listing.fold(d["department_name"]))
	return out


@frappe.whitelist()
def get_tasks():
	"""Thẻ việc: chờ người gọi duyệt, bản nháp của người gọi, quy trình cần rà soát."""
	frappe.has_permission(DT, "read", throw=True)
	user = frappe.session.user
	services = _names(SERVICE, "service_name")
	depts = _names(DEPARTMENT, "department_name")
	fields = ["name", "technical_service", "department", "version_no", "workflow_state"]
	cards = []
	for row in workflow.pending_for(user):
		cards.append(
			{
				"kind": "approve",
				"name": row["name"],
				"state": row["state"],
				"since": row["since"],
				"overdue": row["overdue"],
				"department": row.get("department"),
			}
		)
	drafts = frappe.get_list(
		DT,
		{"workflow_state": listing.DRAFT, "owner": user},
		fields,
		order_by="modified desc",
		limit_page_length=0,
	)
	review = []
	if frappe.has_permission(DT, "write"):
		# quy trình đã ban hành thì mọi khoa đọc được; việc rà soát chỉ là của khoa được gán (NORM-116 YC-04)
		filters = {"workflow_state": listing.PUBLISHED, "needs_review": 1}
		mine = scope.readable_departments(DT, user, "write")
		if mine is not None:
			filters["department"] = ["in", sorted(mine) or [""]]
		review = frappe.get_list(
			DT,
			filters,
			fields,
			order_by="modified desc",
			limit_page_length=0,
		)
	cards += [{"kind": "draft", "name": r["name"], "state": r["workflow_state"]} for r in drafts]
	cards += [{"kind": "review", "name": r["name"], "state": r["workflow_state"]} for r in review]
	total = len(cards)
	cards = cards[:MAX_CARDS]
	history = workflow.history_for([c["name"] for c in cards if c["kind"] == "approve"])
	for card in cards:
		service, version = frappe.db.get_value(DT, card["name"], ["technical_service", "version_no"])
		card.update(service=service, service_name=services.get(service) or service, version_no=version)
		if card["kind"] == "approve":
			card["department_name"] = depts.get(card.get("department")) or card.get("department")
			h = history.get(card["name"]) or {}
			card.update(submit_count=h.get("submit_count", 0), last_return=h.get("last_return"))
		if card["kind"] == "draft":
			reject = workflow._last_reject(card["name"])
			card["returned"] = {"at": reject["at"], "reason": reject["reason"]} if reject else None
	return {"cards": cards, "total": total}


@frappe.whitelist()
def get_services(search=None, group="all", start=0, department=None):
	"""Dịch vụ trong phạm vi khoa, kèm quy trình đại diện và tình trạng chuỗi."""
	frappe.has_permission(DT, "read", throw=True)
	department = department or None
	flags = home._flags_by_service(department)  # kiểm luôn khoa có trong phạm vi
	readable = home.readable_stages()
	names = _names(SERVICE, "service_name")
	procedures = {}
	for row in frappe.get_list(
		DT,
		filters={"department": department} if department else {},
		fields=["name", "technical_service", "version_no", "workflow_state", "needs_review"],
		limit_page_length=0,
	):
		procedures.setdefault(row["technical_service"], []).append(row)
	rows = []
	for code in sorted(flags):
		if listing.matches(search, code, names.get(code)):
			rows.append(
				{
					"service": code,
					"service_name": names.get(code) or code,
					**listing.represent(procedures.get(code, [])),
				}
			)
	out = _page(rows, group, listing.service_groups, listing.SERVICE_GROUPS, start)
	for row in out["rows"]:
		row["label"] = chain.STAGE_LABELS[chain.stage_of(*flags[row["service"]])]
		row["dots"] = home._dots(flags[row["service"]], readable)
	allowed = home._scope_departments()
	out["departments"] = frappe.get_list(
		"NC Department",
		{"name": ["in", list(allowed)]} if allowed is not None else {},
		["name", "department_name"],
		order_by="department_name asc",
		limit_page_length=0,
	)
	return out
