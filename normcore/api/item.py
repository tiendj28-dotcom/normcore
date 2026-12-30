"""API mặt hàng và đơn giá (FEAT-009; FR-RES-004, FR-RES-016, FR-RES-013, FR-ACC-005).

Logic chọn giá nằm ở `normcore/costing/pricing.py`; ở đây chỉ đọc bản ghi (có kiểm quyền) và gọi vào đó.
"""

from decimal import Decimal

import frappe
from frappe import _
from frappe.utils import getdate, nowdate

from normcore.costing import pricing

ITEM = "NC Item"
PRICE = "NC Item Price"
MAX_ITEMS = 100  # một trang danh sách
PRICE_FIELDS = [
	"name",
	"unit_price",
	"price_source",
	"document_no",
	"document_date",
	"valid_from",
	"valid_to",
	"verification_status",
]


def _to_record(r):
	return pricing.PriceRecord(
		name=r.name,
		unit_price=Decimal(str(r.unit_price)),
		price_source=r.price_source,
		document_date=getdate(r.document_date),
		valid_from=getdate(r.valid_from),
		valid_to=getdate(r.valid_to) if r.valid_to else None,
		verified=r.verification_status == "Đã xác minh",
	)


def _records(item):
	rows = frappe.get_list(PRICE, filters={"item": item}, fields=PRICE_FIELDS, limit_page_length=0)
	return [_to_record(r) for r in rows]


@frappe.whitelist()
def get_effective_prices(items):
	"""NORM-115 T12: đơn giá hiệu lực hôm nay của nhiều mặt hàng (một trang danh sách), một truy vấn.
	Mặt hàng không có đơn giá hiệu lực thì không có khóa trong kết quả."""
	frappe.has_permission(PRICE, "read", throw=True)
	codes = [str(x) for x in (frappe.parse_json(items) or [])][:MAX_ITEMS]
	if not codes:
		return {}
	rows = frappe.get_list(
		PRICE, filters={"item": ["in", codes]}, fields=["item", *PRICE_FIELDS], limit_page_length=0
	)
	by_item = {}
	for r in rows:
		by_item.setdefault(r.item, []).append(_to_record(r))
	on = getdate(nowdate())
	out = {}
	for code, records in by_item.items():
		picked = pricing.select_price(records, on)
		if picked is not None:
			out[code] = {"unit_price": str(picked.unit_price), "verified": picked.verified}
	return out


@frappe.whitelist()
def get_effective_price(item, as_of=None):
	"""Đơn giá được dùng cho `item` tại `as_of` (mặc định hôm nay), kèm cảnh báo và đơn giá một đơn vị
	định mức. Không có đơn giá hiệu lực → `price` là None (không bịa số)."""
	if not frappe.has_permission(ITEM, "read", item):
		frappe.throw(_("Bạn không có quyền xem mặt hàng này"), frappe.PermissionError)
	meta = frappe.db.get_value(
		ITEM, item, ["item_type", "norm_units_per_purchase_unit", "norm_uom", "uom"], as_dict=True
	)
	as_of = getdate(as_of or nowdate())
	picked = pricing.select_price(_records(item), as_of)
	if picked is None:
		return {"item": item, "as_of": str(as_of), "price": None, "warnings": [], "norm_unit_price": None}
	units = meta.norm_units_per_purchase_unit
	if not units and meta.item_type not in pricing.NORM_ITEM_TYPES:
		units = 1  # loại khác lùi về 1; ba loại hóa chất thiếu số đơn vị thì không đoán (ASM-098)
	norm_unit_price = pricing.unit_price_per_norm(picked.unit_price, Decimal(str(units))) if units else None
	return {
		"item": item,
		"as_of": str(as_of),
		"price": {
			"name": picked.name,
			"unit_price": str(picked.unit_price),
			"price_source": picked.price_source,
			"valid_from": str(picked.valid_from),
			"valid_to": str(picked.valid_to) if picked.valid_to else None,
			"verified": picked.verified,
		},
		"warnings": list(pricing.price_warnings(picked, as_of)),
		"norm_unit_price": str(norm_unit_price) if norm_unit_price is not None else None,
		"norm_uom": meta.norm_uom or meta.uom,
	}


@frappe.whitelist()
def verify_price(name):
	"""FR-RES-016: chuyển đơn giá sang "Đã xác minh"; từ chối khi chưa có tệp chứng từ (UC-008 2f)."""
	doc = frappe.get_doc(PRICE, name)
	doc.check_permission("write")
	doc.verification_status = "Đã xác minh"
	doc.save()
	return {"name": doc.name, "verified_by": doc.verified_by, "verified_on": str(doc.verified_on)}


@frappe.whitelist()
def get_equivalent_items(item):
	"""FR-RES-013: các mặt hàng cùng nhóm tương đương (không tính chính nó); dùng cho BR-ADJ-003 sau này."""
	if not frappe.has_permission(ITEM, "read", item):
		frappe.throw(_("Bạn không có quyền xem mặt hàng này"), frappe.PermissionError)
	group = frappe.db.get_value(ITEM, item, "equivalent_group")
	if not group:
		return []
	return frappe.get_list(
		ITEM,
		filters={"equivalent_group": group, "name": ["!=", item]},
		fields=["name", "item_name", "uom"],
		order_by="name",
		limit_page_length=0,
	)
