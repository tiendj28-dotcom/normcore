"""Dòng Phụ cấp theo ca của bộ định mức (FEAT-040; FR-NORM-026 đến 028, FR-NORM-016).

Đặt riêng vì `api/norm.py` được canh không đổi (AMD-040-01): mức tạm tính, xác nhận dòng, thêm dòng còn thiếu.
"""

from decimal import Decimal

import frappe
from frappe import _
from frappe.utils import getdate, now_datetime, today

from normcore.api import norm
from normcore.core import settings
from normcore.costing import allowance, engine
from normcore.costing import provisional as prov
from normcore.nc_costing.doctype.nc_allowance_rate_set.nc_allowance_rate_set import load_sets
from normcore.norm import validation


def _dec(v) -> Decimal:
	return Decimal(str(v or 0))


def _rate(cls, role, group, sets):
	"""-> (allowance.Applied | None, lý do thiếu)."""
	if not allowance.has_class(cls):
		return None, _("Dịch vụ chưa có loại hưởng phụ cấp")
	if group not in allowance.GROUPS:
		return None, _("Chưa khai nhóm tự chủ tài chính")
	found = allowance.applied(getdate(today()), group, cls, role, sets)
	return found, "" if found else _(norm.NO_PRICE)


def _cost(line, found) -> dict:
	if line["is_excluded"]:
		return {"rate": None, "amount": "0"}
	authority = _dec(line["authority_qty"]) or None
	q = engine.applied_qty(_dec(line["hospital_qty"]), authority)
	amount = prov.line_amount("LABOR", q, found.rate, labor_basis=allowance.PER_CASE)
	return {"rate": str(found.rate), "amount": str(amount)}


def apply_costs(data) -> dict:
	"""Điền mức và thành tiền tạm tính cho dòng theo ca trong kết quả của `norm.get_norm_set`.

	Chưa trừ phần ngân sách nhà nước bảo đảm (AMD-ND192-01 mục 8). Bộ không có dòng theo ca thì giữ nguyên."""
	doc = data["doc"]
	cls = frappe.db.get_value("NC Technical Service", doc["technical_service"], "allowance_class")
	data["allowance"] = {
		"allowance_class": cls or None,
		"class_label": allowance.CLASS_LABEL.get(cls),
		"missing_roles": [
			allowance.ROLE_LABEL[r]
			for r in allowance.missing_roles([x for g in data["groups"] for x in g["lines"]])
		]
		if allowance.has_class(cls)
		else [],
	}
	if not any(validation.is_per_case(x) for g in data["groups"] for x in g["lines"]):
		return data
	group, sets = settings.get("autonomy_group"), load_sets()
	for g in data["groups"]:
		for x in g["lines"]:
			if not validation.is_per_case(x):
				continue
			role = x["allowance_role"]
			x["unlinked"] = False
			x["resource_label"] = f"{allowance.LINE_LABEL} · {allowance.ROLE_LABEL.get(role, '')}"
			found, why = _rate(cls, role, group, sets)
			x["rate_set"] = found.rate_set.label if found else None
			x["rate_capped"] = bool(found and found.capped)
			x["cost"] = _cost(x, found) if found or x["is_excluded"] else {"missing": why}
		g["total"] = norm._total(g["lines"])
	rows = [
		(
			"service" if x["service_level"] else (x["step_id"] or "service"),
			x["component"],
			Decimal(x["cost"]["amount"]) if x["cost"].get("amount") is not None else None,
			bool(x["is_excluded"]),
		)
		for g in data["groups"]
		for x in g["lines"]
	]
	total = prov.summarize(rows)
	data["summary"].update(
		by_step_component={
			k: {c: str(v) for c, v in comps.items()} for k, comps in total["by_step_component"].items()
		},
		by_component={c: str(v) for c, v in total["by_component"].items()},
		total=str(total["total"]),
		incomplete=total["incomplete"],
	)
	return data


@frappe.whitelist()
def confirm_allowance_line(norm_set, line_id):
	"""Xác nhận một dòng theo ca: cùng vai trò, trạng thái và quyền với `norm.confirm_line`."""
	norm._need_role("confirm_line")
	ns = norm._load(norm_set, "write")
	norm._need_draft(ns)
	row = norm._line(ns, line_id)
	if not validation.is_per_case(row.as_dict()):
		frappe.throw(_("Dòng {0} không phải dòng Phụ cấp theo ca").format(line_id))
	if not row.is_excluded and (row.hospital_qty or 0) < 1:
		frappe.throw(_("Dòng {0} chưa nhập số người, chưa xác nhận được").format(line_id))
	row.confirmed_by = frappe.session.user
	row.confirmed_on = now_datetime()
	ns.flags.norm_action = "confirm_line"
	ns.save()
	return {"line_id": line_id}


@frappe.whitelist()
def add_allowance_lines(norm_set):
	"""Thêm dòng theo ca còn thiếu vào bộ "Nháp" (dịch vụ được khai loại hưởng phụ cấp sau khi lập bộ)."""
	ns = norm._load(norm_set, "write")
	norm._need_draft(ns)
	before = len(ns.lines)
	ns.add_allowance_lines()
	added = len(ns.lines) - before
	if added:
		ns.flags.norm_action = "add_allowance_lines"
		ns.save()
	return {"added": added}
