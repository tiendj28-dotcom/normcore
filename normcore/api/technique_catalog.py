"""Danh mục kỹ thuật QĐ 2538 (AMD-SVC2538-01): nạp dữ liệu nền và chuẩn bị dòng nhập dịch vụ."""

import frappe
from frappe.utils import now

from normcore.procedure import technique_catalog as tc

DOCTYPE = "NC Technique Catalog"


def ensure_specialties():
	"""30 chương của Phụ lục 1 thành NC Specialty mã "1" đến "30". Không ghi đè bản ghi đã có."""
	for no, name in tc.CHAPTERS:
		code = tc.chapter_code(no)
		if not frappe.db.exists("NC Specialty", code):
			frappe.get_doc(
				{"doctype": "NC Specialty", "specialty_code": code, "specialty_name": name}
			).insert(ignore_permissions=True)


def ensure_catalog():
	"""FR-SVC-012: nạp các dòng còn thiếu của danh mục; đủ dòng thì không làm gì (chạy mỗi lần migrate)."""
	if frappe.db.count(DOCTYPE) >= tc.EXPECTED_ROWS:
		return 0
	existing = set(frappe.get_all(DOCTYPE, pluck="name"))
	rows = [r for r in tc.read_rows() if r["catalog_code"] not in existing]
	if not rows:
		return 0
	ts, user = now(), frappe.session.user or "Administrator"
	fields = ["name", "creation", "modified", "owner", "modified_by", "docstatus", "idx", *rows[0].keys()]
	values = [(r["catalog_code"], ts, ts, user, user, 0, 0, *r.values()) for r in rows]
	frappe.db.bulk_insert(DOCTYPE, fields, values, ignore_duplicates=True)
	return len(rows)


def mark_out_of_catalog():
	"""TBD-20 (tạm): dịch vụ đã có trước sửa đổi, chưa gắn mã danh mục, được đánh dấu "Ngoài danh mục"."""
	frappe.db.sql(
		"""update `tabNC Technical Service` set out_of_catalog = 1
		where ifnull(catalog_code, '') = '' and ifnull(out_of_catalog, 0) = 0"""
	)


def setup():
	"""after_install, after_migrate (hook_registry/SVC-2538.json)."""
	ensure_specialties()
	ensure_catalog()
	mark_out_of_catalog()


def prepare_service_row(values: dict) -> dict:
	"""Bộ nhập dịch vụ (FR-SVC-001): mã danh mục thì tên, chuyên khoa lấy từ danh mục (dòng mới, hoặc dịch vụ
	đã gắn mã danh mục). Dịch vụ cũ ngoài danh mục trùng mã giữ nguyên tên người dùng nhập."""
	code = values.get("service_code")
	if not code:
		return {}
	if frappe.db.exists("NC Technical Service", code):
		if frappe.db.get_value("NC Technical Service", code, "catalog_code") != code:
			return {}
	cat = frappe.db.get_value(DOCTYPE, code, ["technique_name", "chapter"], as_dict=True)
	if not cat:
		return {}
	return {"service_name": cat.technique_name, "specialty": cat.chapter}
