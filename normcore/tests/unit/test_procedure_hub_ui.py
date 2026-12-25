"""AMD-QTKT-UI-02: quy ước giao diện của khung NormCore và trang procedure-hub."""

import csv
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SHELL = ROOT / "public" / "js" / "nc_shell.js"
PAGE = ROOT / "nc_procedure" / "page" / "procedure_hub"
HUB = ROOT / "public" / "js" / "procedure_hub"
FILES = [SHELL, PAGE / "procedure_hub.js", *sorted(HUB.glob("*"))]
CALL = re.compile(r"""__\(\s*(["'])(.+?)\1(?:,\s*null,\s*(?:(["'])(.+?)\3|(CTX)))?""")


def test_khong_ma_mau_cung():
	for f in FILES:
		assert not re.search(r"#[0-9a-fA-F]{3,8}\b|rgba?\(|hsla?\(", f.read_text(encoding="utf-8")), f.name


def test_moi_chuoi_co_ban_dich_dung_ngu_canh():
	with open(ROOT / "translations" / "vi.csv", encoding="utf-8", newline="") as fh:
		known = {(r[0], r[2] if len(r) > 2 else "") for r in csv.reader(fh) if r}
	used = set()
	for f in FILES:
		for m in CALL.finditer(f.read_text(encoding="utf-8")):
			used.add((m[2], m[4] or ("Procedure Hub" if m[5] else "")))
	assert used and sorted(used - known) == []


def test_vai_tro_vao_trang_giong_trinh_soan():
	def roles(path):
		return {r["role"] for r in json.loads(path.read_text(encoding="utf-8"))["roles"]}

	editor = ROOT / "nc_procedure" / "page" / "procedure_editor" / "procedure_editor.json"
	assert roles(PAGE / "procedure_hub.json") == roles(editor)


def test_khung_nap_qua_hook_va_khong_chuyen_huong_danh_sach_goc():
	hook = json.loads((ROOT / "hook_registry" / "UX-QTKT.json").read_text(encoding="utf-8"))
	assert "/assets/normcore/js/nc_shell.js" in hook["app_include_js"]
	js = SHELL.read_text(encoding="utf-8")
	assert "replace_route" not in js
	assert 'frappe.set_route("List", LIST, "List")' in js


def test_ten_trang_khac_ten_danh_sach_goc():
	page = json.loads((PAGE / "procedure_hub.json").read_text(encoding="utf-8"))
	assert page["title"] == "Danh sách quy trình"


def test_api_chi_doc():
	py = (ROOT / "api" / "procedure_hub.py").read_text(encoding="utf-8")
	assert not re.search(r"\.(save|insert|delete|submit|set_value|db_set)\(|ignore_permissions", py)
	assert py.count("@frappe.whitelist()") == py.count('frappe.has_permission(DT, "read", throw=True)') == 3
