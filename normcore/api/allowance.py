"""API bộ mức phụ cấp (FEAT-040; FR-RES-027 đến 030, FR-ADM-008): mức nhà nước đặt cạnh mức của đơn vị, mức sẽ bị hạ."""

import frappe
from frappe import _
from frappe.utils import cint, getdate, today

from normcore.core import settings
from normcore.costing import allowance
from normcore.nc_costing.doctype.nc_allowance_rate_set.nc_allowance_rate_set import (
	DT,
	load_sets,
	lowered_rates,
)

RUN = "NC Costing Run"


def is_system(name) -> bool:
	return bool(cint(frappe.db.get_value(DT, name, "is_system")))


@frappe.whitelist()
def get_state_rates(on=None):
	"""Mức nhà nước có hiệu lực tại ngày `on` và nhóm tự chủ đang khai, cho bảng nhập mức của đơn vị."""
	frappe.has_permission(DT, "read", throw=True)
	group = settings.get("autonomy_group") or ""
	state = allowance.state_set(load_sets(allowance.STATE), getdate(on or today()))
	return {
		"group": group,
		"limited": group in allowance.GROUPS and not allowance.self_decide(group),
		"note": allowance.GROUP_NOTE[allowance.self_decide(group)] if group in allowance.GROUPS else "",
		"rate_set": state.label if state else "",
		"classes": [[c, _(allowance.CLASS_LABEL[c])] for c in allowance.CLASSES],
		"roles": [[r, _(allowance.ROLE_LABEL[r])] for r in allowance.ROLES],
		"surgery": {f"{c}|{r}": float(v) for (c, r), v in state.surgery.items()} if state else {},
		"oncall": {k: float(v) for k, v in state.oncall.items()} if state else {},
	}


@frappe.whitelist()
def suggest_run_inputs(costing_date=None, fiscal_year=None, accounting_import=None):
	"""YC-18: tỷ lệ ngân sách và hệ số quỹ trực đề xuất theo đầu vào đang chọn trên form, trước khi lưu lần tính."""
	from normcore.nc_costing.doctype.nc_costing_run import allowance_inputs

	if not (frappe.has_permission(RUN, "create") or frappe.has_permission(RUN, "write")):
		frappe.throw(_("Bạn không có quyền lập lần tính giá"), frappe.PermissionError)
	if accounting_import:
		frappe.has_permission("NC Accounting Import", "read", doc=accounting_import, throw=True)
	found = allowance_inputs.suggest(
		frappe._dict(
			costing_date=costing_date or None,
			fiscal_year=cint(fiscal_year) or None,
			accounting_import=accounting_import or None,
		)
	)
	group = found["autonomy_group"]
	return {
		"group": group or "",
		"fixed_pct": bool(group and allowance.self_decide(group)),
		"surgery_state_pct": found["surgery_state_pct_suggested"],
		"oncall_factor": found["oncall_factor_suggested"],
	}


@frappe.whitelist()
def get_lowered_rates(group):
	"""Các mức của đơn vị sẽ bị hạ về mức nhà nước khi thuộc `group`; người không đọc được bộ mức nhận danh sách trống."""
	if not frappe.has_permission(DT, "read"):
		return []
	return [r["text"] for r in lowered_rates(group)]
