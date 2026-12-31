"""Nhãn và tỷ trọng cho bảng giải trình (NORM-115 L6). Chỉ để hiển thị; không đổi số tiền (golden)."""

from __future__ import annotations

from decimal import Decimal

from normcore.core.plain import strip_codes
from normcore.costing.allocation import VOLUME_WARNING
from normcore.costing.allowance import CLASS_LABEL, ROLE_LABEL
from normcore.costing.engine import _STALE, _UNVERIFIED, COMPONENT_LABEL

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


# Dòng phân bổ mang mã loại chi phí, không phải mã cấu phần
CATEGORY_LABEL = {
	"LABOR_SURGERY": "Phụ cấp phẫu thuật, thủ thuật",
	"LABOR_ONCALL": "Phụ cấp trực",
	"DRUG_SUPPLY": "Thuốc, vật tư",
	"DEPRECIATION": "Khấu hao",
	"UTILITY": "Điện, nước",
	"MANAGEMENT": "Quản lý chung",
}
_WORDS = (
	(" (ZERO)", ""),
	(" (CONTINUE)", ""),
	(": ZERO", ": tính bằng 0"),
	(": CONTINUE", ": tiếp tục tính"),
)


def plain_message(text):
	out = strip_codes(text) or ""
	for old, new in _WORDS:
		out = out.replace(old, new)
	return out


def split_messages(*texts):
	"""Tách thông báo tính giá thành từng câu, bỏ mã nội bộ, bỏ câu trùng, giữ thứ tự (N15).

	`allocation.mark_volume` nối cảnh báo sản lượng vào sau câu có sẵn bằng "; " nên tách riêng câu đó; các
	dấu "; " khác nằm giữa danh sách của cùng một câu thì giữ.
	"""
	out = []
	for text in texts:
		for line in str(text or "").replace(f"; {VOLUME_WARNING}", f"\n{VOLUME_WARNING}").split("\n"):
			line = plain_message(line)
			if line and line not in out:
				out.append(line)
	return out


def line_warnings(lines):
	"""Cảnh báo đơn giá của từng dòng chi phí: [(tên nguồn lực, cảnh báo nối "; ")] → câu hiện ra.

	Chỉ lấy hai loại làm dịch vụ thành "Cảnh báo" (engine.cost_service).
	"""
	out = []
	for label, warning in lines:
		for part in str(warning or "").split("; "):
			if _STALE in part or _UNVERIFIED in part:
				text = f"{label}: {plain_message(part)}" if label else plain_message(part)
				if text not in out:
					out.append(text)
	return out


def direct_by_step(lines):
	"""Dòng trực tiếp gom theo bước, bước chung ("") ở cuối: [(mã bước, tổng tiền, [dòng])] (L6)."""
	steps = {}
	for line in lines:
		steps.setdefault(line.step_id or "", []).append(line)
	return [
		(step, sum((x.amount for x in rows), Decimal(0)), rows)
		for step, rows in sorted(steps.items(), key=lambda kv: (kv[0] == "", kv[0]))
	]


def allowance_detail(line) -> dict | None:
	"""FR-COST-040: các số của một dòng Phụ cấp theo ca; dòng khác trả None. `line` là engine.CostLine."""
	if not line.allowance_role:
		return None
	return {
		"allowance_class": line.allowance_class,
		"class_label": CLASS_LABEL.get(line.allowance_class, line.allowance_class),
		"role_label": ROLE_LABEL.get(line.allowance_role, line.allowance_role),
		"people": float(line.applied_qty or 0),
		"rate": float(line.unit_rate or 0),
		"state_rate": float(line.state_rate or 0),
		"rate_set": line.rate_set,
		"rate_set_label": line.rate_source,
		"gross_amount": float(line.gross_amount or 0),
		"state_funded_amount": float(line.state_funded_amount or 0),
		"amount": float(line.amount or 0),
	}


def basis_label(rate_source):
	""" "Cấp 2 · LABOR_MIN" → "Cấp 2 · Phút nhân công"; chuỗi lạ giữ nguyên."""
	if not rate_source or "·" not in rate_source:
		return rate_source
	level, _sep, driver = (x.strip() for x in rate_source.partition("·"))
	return f"{level} · {BASIS_LABEL.get(driver, driver)}"


def source_label(rate_source):
	"""YC-35: kết quả đã lưu trước đây ghi số văn bản hai lần ("… 192/… · 192/…"); hiện một lần."""
	head, sep, tail = (rate_source or "").rpartition(" · ")
	return head if sep and tail and head.endswith(tail) else rate_source


def component_label(component):
	return CATEGORY_LABEL.get(component) or COMPONENT_LABEL.get(component, component)


def structure_rows(direct_parts, alloc_total, full_cost):
	"""Cơ cấu giá thành: các thành phần trực tiếp cộng một dòng phân bổ (nếu có), tỷ trọng so với giá thành.

	`direct_parts`: [(mã thành phần, số tiền)]; thành phần bằng 0 bị bỏ. Tổng tỷ trọng đủ 100% khi các phần
	cộng lại bằng giá thành.
	"""
	rows = [(name, component_label(name), Decimal(str(amount))) for name, amount in direct_parts if amount]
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
