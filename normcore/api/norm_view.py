"""Bộ định mức cho giao diện /nc (NORM-115 T23; L9, C4, C5, T12). Chỉ đọc; không sửa `api/norm.py` (ASM-NORM115-16).

Thêm vào kết quả của `norm.get_norm_set`: đơn vị của đơn giá, đơn giá của dòng tính ở lần tính giá, số dòng thiếu
đơn giá, tên khoa và hệ số k của lần tính gần nhất. Không tính thành tiền mới.
"""

import frappe
from frappe import _

from normcore.api import norm, norm_allowance, norm_version
from normcore.norm import validation

HOURLY = ("LABOR", "EQUIPMENT", "INFRA")


def rate_unit(component, reuse_count=1, uom=None) -> dict:
	"""Đơn vị của đơn giá: giờ với nhân lực, thiết bị, phòng; vật tư dùng lại thì chia số lần dùng (C4)."""
	if component in HOURLY:
		return {"unit": "giờ", "divided_by": None}
	if reuse_count and int(reuse_count) > 1:
		return {"unit": None, "divided_by": int(reuse_count)}
	return {"unit": uom or None, "divided_by": None}


def _latest_k(norm_set):
	"""Hệ số k của lần tính "Đã tính"/"Đã khóa" gần nhất dùng bộ này mà người gọi đọc được; chưa có thì None."""
	rows = frappe.get_all(
		"NC Test System Cost",
		{"norm_set": norm_set, "parenttype": "NC Service Cost"},
		["parent", "k_factor", "k_estimated"],
		order_by="creation desc",
		limit_page_length=20,
	)
	for r in rows:
		if not r.k_factor or not frappe.has_permission("NC Service Cost", "read", doc=r.parent):
			continue
		run = frappe.db.get_value("NC Service Cost", r.parent, "costing_run")
		return {"value": r.k_factor, "estimated": bool(r.k_estimated), "costing_run": run}
	return None


@frappe.whitelist()
def get_norm_view(norm_set):
	data = norm_allowance.apply_costs(norm.get_norm_set(norm_set))  # kiểm quyền đọc ở đây
	prices = norm._Prices()
	no_price = _(norm.NO_PRICE)
	missing = 0
	for group in data["groups"]:
		for line in group["lines"]:
			if validation.is_per_case(line):
				line.update({"unit": "người", "divided_by": None})
				line["no_price"] = bool(line["cost"].get("missing"))
				missing += line["no_price"]
				continue
			line.update(rate_unit(line["component"], prices.reuse(line), line.get("uom")))
			cost = line["cost"]
			if (
				cost.get("missing") and cost["missing"] != no_price
			):  # tính ở lần tính giá: vẫn hiện đơn giá (L9)
				rate = prices.rate(line)
				line["cost"] = {**cost, "rate": str(rate) if rate is not None else None, "deferred": True}
				no_rate = rate is None
			else:
				no_rate = bool(cost.get("missing"))
			line["no_price"] = no_rate and not line["excluded"]
			missing += line["no_price"]
	data["doc"]["department_name"] = frappe.db.get_value(
		"NC Department", data["doc"]["department"], "department_name"
	)
	data["doc"]["open_version"] = norm_version.open_version(frappe._dict(data["doc"]))
	data["missing_price_count"] = missing
	data["deferred_count"] = sum(
		1 for g in data["groups"] for x in g["lines"] if x["cost"].get("deferred") and not x["excluded"]
	)
	lines = [x for g in data["groups"] for x in g["lines"]]
	open_lines = [x for x in lines if not x.get("confirmed_by")]
	data["unconfirmed_count"] = len(open_lines)
	# điều kiện của norm.confirm_line: đã liên kết danh mục, không còn đề xuất AI, không thuộc bước đã bỏ
	data["confirmable"] = [
		x["line_id"]
		for x in open_lines
		if (validation.is_per_case(x) and (x["is_excluded"] or (x["hospital_qty"] or 0) >= 1))
		or (x["resource"] and not x["ai_suggested"] and not x["step_removed"])
	]
	data["k_factor"] = _latest_k(norm_set) if data["doc"]["test_system"] else None
	return data
