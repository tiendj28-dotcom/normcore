"""Nhãn và tỷ trọng cho bảng giải trình (NORM-115 L6). Chỉ để hiển thị; không đổi số tiền (golden)."""

from __future__ import annotations

from decimal import Decimal

from normcore.costing.engine import COMPONENT_LABEL

ALLOCATION_LABEL = "Chi phí phân bổ"
BASIS_LABEL = {
	"LABOR_MIN": "Phút nhân công",
	"MACHINE_MIN": "Phút máy",
	"VOLUME": "Sản lượng",
	"DIRECT_COST": "Chi phí trực tiếp",
	"REVENUE": "Doanh thu",
	"HEADCOUNT": "Số nhân lực",
	"AREA": "Diện tích",
}


def basis_label(rate_source):
	""" "Cấp 2 · LABOR_MIN" → "Cấp 2 · Phút nhân công"; chuỗi lạ giữ nguyên."""
	if not rate_source or "·" not in rate_source:
		return rate_source
	level, _sep, driver = (x.strip() for x in rate_source.partition("·"))
	return f"{level} · {BASIS_LABEL.get(driver, driver)}"


def component_label(component):
	return COMPONENT_LABEL.get(component, component)


def structure_rows(direct_parts, alloc_total, full_cost):
	"""Cơ cấu giá thành: các thành phần trực tiếp cộng một dòng phân bổ (nếu có), tỷ trọng so với giá thành.

	`direct_parts`: [(mã thành phần, số tiền)]; thành phần bằng 0 bị bỏ. Tổng tỷ trọng đủ 100% khi các phần
	cộng lại bằng giá thành.
	"""
	rows = [(name, COMPONENT_LABEL[name], Decimal(str(amount))) for name, amount in direct_parts if amount]
	if alloc_total and Decimal(str(alloc_total)) > 0:
		rows.append(("ALLOCATION", ALLOCATION_LABEL, Decimal(str(alloc_total))))
	total = Decimal(str(full_cost or 0))
	return [
		{
			"component": name,
			"label": label,
			"amount": float(amount),
			"share_pct": round(float(amount) / float(total) * 100, 2) if total else 0,
		}
		for name, label, amount in rows
	]
