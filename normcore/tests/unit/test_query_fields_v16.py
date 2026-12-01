"""Kiểm tĩnh: không truyền hàm SQL dạng chuỗi (ví dụ "max(version_no)", "count(name) as n") vào trường chọn của
frappe.get_all / get_list / db.get_value / get_values. Frappe v15 tự phân tích chuỗi này, Frappe v16 chặn
(`frappe/database/query.py` `_validate_select_field` → ValidationError, HTTP 417). CI chạy trên v15 nên cần kiểm
tĩnh để lỗi chỉ có trên v16 không lọt (create_norm_set hỏng vì next_version dùng "max(version_no)").
Chỉ quét mã app, không quét tệp test (test_*.py): sửa test nằm ngoài phạm vi bản sửa này."""

import ast
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
# Cùng mẫu với FUNCTION_CALL_PATTERN của Frappe v16
FUNCTION_CALL = re.compile(r"^\s*[a-zA-Z_][a-zA-Z0-9_]*\s*\(", flags=re.ASCII)
# Tên hàm → vị trí đối số trường chọn (doctype, filters, fields/fieldname)
FIELD_ARG = {"get_all": 2, "get_list": 2, "get_value": 2, "get_values": 2}
FIELD_KWARGS = {"fields", "fieldname", "pluck"}


def _strings(node):
	"""Mọi chuỗi hằng trong node (chuỗi đơn, list, tuple, set)."""
	if isinstance(node, ast.Constant) and isinstance(node.value, str):
		yield node.value
	elif isinstance(node, ast.List | ast.Tuple | ast.Set):
		for elt in node.elts:
			yield from _strings(elt)


def _select_fields(call):
	name = call.func.attr if isinstance(call.func, ast.Attribute) else getattr(call.func, "id", None)
	if name not in FIELD_ARG:
		return
	pos = FIELD_ARG[name]
	if len(call.args) > pos:
		yield from _strings(call.args[pos])
	for kw in call.keywords:
		if kw.arg in FIELD_KWARGS:
			yield from _strings(kw.value)


def violations(source, filename="<string>"):
	found = []
	for node in ast.walk(ast.parse(source, filename)):
		if isinstance(node, ast.Call):
			found += [(node.lineno, s) for s in _select_fields(node) if FUNCTION_CALL.match(s)]
	return found


class TestQueryFieldsV16(unittest.TestCase):
	def test_khong_co_ham_sql_dang_chuoi_trong_truong_chon(self):
		found = []
		for path in sorted(ROOT.rglob("*.py")):
			if path.name.startswith("test_") or "tests" in path.relative_to(ROOT).parts:
				continue
			rel = path.relative_to(ROOT.parent)
			found += [
				f"{rel}:{line}: {s!r}" for line, s in violations(path.read_text(encoding="utf-8"), str(path))
			]
		self.assertEqual(found, [], "Dùng cú pháp chạy được cả v15 và v16 (ví dụ order_by + limit=1)")

	def test_bat_duoc_cac_dang_vi_pham(self):
		src = (
			'frappe.db.get_value("NC Norm Set", {}, "max(version_no)")\n'
			'frappe.get_all("NC Audit Event", fields=["count(name) as n"])\n'
			'frappe.get_list("NC Item", {}, ["name", "sum(qty)"])\n'
			'frappe.get_all("NC Item", pluck="max(name)")\n'
		)
		self.assertEqual([line for line, _s in violations(src)], [1, 2, 3, 4])

	def test_khong_bat_nham_truong_hop_le(self):
		src = (
			'frappe.get_all("NC Norm Set", {"status": "Nháp (cũ)"}, pluck="version_no", order_by="version_no desc")\n'
			'frappe.db.get_value("NC Item", "X", ["item_name", "uom as unit"], as_dict=True)\n'
			'frappe.throw(_("max(x) không phải trường chọn"))\n'
		)
		self.assertEqual(violations(src), [])


if __name__ == "__main__":
	unittest.main()
