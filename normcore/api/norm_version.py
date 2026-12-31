"""Phiên bản mới của bộ định mức (NORM-116 YC-08).

Thay `norm.new_version` cho mọi lời gọi từ giao diện (`override_whitelisted_methods` ở `hooks.py`). Không sửa
`api/norm.py`: ba test cũ khóa tệp đó không đổi so với develop (AMD-025-02, ASM-029-18).
"""

import frappe
from frappe import _

from normcore.api import norm
from normcore.api.scenario_norm import _build_next_version


def open_version(ns):
	"""Bộ đang soạn (Nháp, Đã xác nhận chuyên môn) mà "Tạo phiên bản mới" sẽ mở thay vì tạo thêm; không có thì None.
	Có quy trình mới hơn: bộ theo quy trình đó (ASM-013-03). Không thì bộ có số phiên bản cao hơn bộ này; bản nháp
	số thấp hơn là bản cũ bỏ dở nên không chặn (sửa ASM-012-09)."""
	filters = {
		"technical_service": ns.technical_service,
		"department": ns.department,
		"test_system": ns.test_system or ["is", "not set"],  # ASM-034-14
		"status": ["in", [norm.DRAFT, norm.CONFIRMED]],
	}
	newer = norm._newer_procedure(ns)
	if newer:
		filters["procedure"] = newer
	else:
		filters["version_no"] = [">", ns.version_no]
	rows = frappe.get_all(norm.NS, filters, ["name", "version_no"], order_by="version_no desc", limit=1)
	return rows[0] if rows else None


@frappe.whitelist()
def new_version(norm_set):
	frappe.has_permission(norm.NS, "create", throw=True)
	src = norm._load(norm_set, "write")
	if src.status != norm.LOCKED or norm._newer_procedure(src):
		return norm.new_version(norm_set)
	existing = open_version(src)
	if existing:
		return {
			"name": existing.name,
			"existing": 1,
			"message": _("Đã có bộ định mức đang soạn: {0}").format(existing.name),
		}
	new = _build_next_version(src)
	new.insert()
	return {"name": new.name}
