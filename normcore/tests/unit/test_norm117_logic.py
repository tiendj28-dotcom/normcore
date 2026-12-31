"""NORM-117, phiếu cập nhật v1 đợt 3 và 4: logic thuần và giao diện /nc."""

import re
from datetime import date
from io import BytesIO
from pathlib import Path

from openpyxl import load_workbook

from normcore.core import numbering
from normcore.core.import_sets import NC_ACCOUNT_MAPPING
from normcore.core.importer import build_template, normalize
from normcore.costing import explanation, snapshot
from normcore.costing.accounting import COST_CATEGORIES, COST_CATEGORY_LABELS
from normcore.exports import annex
from normcore.procedure import chain
from normcore.tests.unit.test_norm115_nc_small import scenario

SERVICE = {
	"service_code": "DV-1",
	"service_name": "Dịch vụ một",
	"department": "K01",
	"department_name": "Khoa Ngoại",
	"volume": 500.0,
	"price_category": "GIA-BV",
	"price_category_name": "Giá bệnh viện",
	"direct_labor": 1000,
	"direct_surgery": 912000,
	"surgery_state_funded": 608000,
	"alloc_labor": 100,
	"full_cost": 913100,
	"alloc_lines": [
		{"component": "LABOR", "allocation_rule": "3nu52qfco7", "rule_name": "Lương gián tiếp", "amount": 100}
	],
}
DATA = {
	"run": {
		"name": "TG-1",
		"costing_date": date(2026, 8, 1),
		"price_category": "GIA-BV",
		"price_category_name": "Giá bệnh viện",
	},
	"services": [SERVICE],
}


def test_YC13_phu_luc_ii_ghi_phan_ngan_sach_da_tru():
	row = lambda svc: next((r for r in annex.annex_rows_ii(svc) if "Phụ cấp phẫu" in r[1]), None)  # noqa: E731
	assert "608.000" in row(SERVICE)[4] and row(SERVICE)[2] == 912000
	assert row({**SERVICE, "surgery_state_funded": 0})[4] == ""
	# ngân sách bảo đảm hết: tiền vào giá bằng 0 nhưng dòng vẫn phải hiện
	assert "608.000" in row({**SERVICE, "direct_surgery": 0})[4]
	assert row({**SERVICE, "direct_surgery": 0, "surgery_state_funded": 0}) is None


def test_YC20_YC21_phu_luc_in_ten_khong_in_ma():
	for build in (annex.build_annex_ii, annex.build_annex_iii, annex.build_annex_iv, annex.build_annex_v):
		ws = load_workbook(BytesIO(build(DATA))).worksheets[0]
		text = " | ".join(str(c) for r in ws.iter_rows(values_only=True) for c in r if c is not None)
		assert "Khoa Ngoại" in text and "Giá bệnh viện" in text, build.__name__
		for code in ("K01", "GIA-BV", "500.0", "LABOR", "3nu52qfco7"):
			assert code not in text, (build.__name__, code)
	rows = annex.annex_rows_iv(SERVICE)
	assert rows[2][1:4] == ["Nhân công", "Phân bổ", "Lương gián tiếp"]
	assert annex.annex_rows_iii({**SERVICE, "volume": 12.5})[3] == 12.5


def test_YC30_dem_tiep_tu_so_lon_nhat():
	assert numbering.largest_number(["HSTT-2026-0009", "HSTT-2025-0118", "mã khác", None]) == 118
	assert numbering.largest_number([]) == 0


def test_YC34_cau_bao_khac_biet_dung_nhan():
	row = lambda v: {"key": ("cost", "DV", "K1"), "values": {"accumulation": v}}  # noqa: E731
	got = snapshot.diff_rows([row(1)], [row(2)], label_of=lambda kind, f: f"{kind}: Tích lũy")
	assert got == ["DV · K1 · cost: Tích lũy: 1 ≠ 2"]


def test_YC35_nguon_da_luu_khong_lap_so_van_ban():
	assert explanation.source_label("Mức theo 192/2026/NĐ-CP · 192/2026/NĐ-CP") == "Mức theo 192/2026/NĐ-CP"
	for same in ("QCCT · 12/2026", "Cấp 2 · LABOR_MIN", "", None):
		assert explanation.source_label(same) == same


def test_YC36_bang_anh_xa_nhan_ten_tieng_viet_va_ma():
	column = next(c for c in NC_ACCOUNT_MAPPING.columns if c.fieldname == "cost_category")
	assert set(COST_CATEGORY_LABELS) == set(COST_CATEGORIES)
	for code, label in COST_CATEGORY_LABELS.items():
		assert normalize(column, code) == normalize(column, f" {label.upper()} ") == code
	try:
		normalize(column, "Tiền điện thoại")
	except ValueError as e:
		assert "Nhân công" in str(e) and "LABOR" not in str(e)
	else:
		raise AssertionError("tên lạ phải bị từ chối")
	sample = [c.value for c in load_workbook(BytesIO(build_template(NC_ACCOUNT_MAPPING))).active[2]]
	assert "Nhân công" in sample and "LABOR" not in sample


def test_YC42_nhan_tinh_trang_chuoi():
	labels = chain.STAGE_LABELS
	got = [labels[k] for k in ("procedure", "norm_locked", "costed")]
	assert got == ["Mới có quy trình", "Mới có định mức", "Mới tính giá"]


def test_YC26_luu_xong_tu_kiem_lai():
	r = scenario("recheck")
	assert r == {"before": ["Phần Chỉ định còn trống"], "after": [], "checks": 2, "note": ""}


def test_YC29_canh_bao_noi_dung_dung_ten_phan_cua_mau():
	(none, *_rest) = scenario("lab_titles")
	assert none == ["3 chỗ ghi Chưa có căn cứ: An toàn, Đại cương, Chung", "phan-cautions"]


def test_YC33_gia_thanh_dan_ve_ket_qua_dang_xem():
	r = scenario("explain_own")
	assert [(x["name"], x["status"], x["date"]) for x in r["cost"]] == [("SC-1", "Đã khóa", "2026-08-01")]
	assert r["norm"] == ["DM-1"]


def test_YC41_khong_xem_duoc_gia_thi_noi_ro():
	r = scenario("chain_price")
	assert r["doctor"] == r["noRight"] == "không có quyền xem"
	assert (r["empty"], r["costed"], r["costedOnly"], r["approved"]) == (
		"chưa có",
		"đang làm",
		"đang làm",
		"đã xong",
	)


def test_khong_nhap_hang_so_co_ten_tu_tep_vue():
	"""Bộ dựng của Frappe chỉ giữ phần xuất mặc định của tệp .vue; nhập theo tên thì cả gói không dựng được."""
	root = Path(__file__).resolve().parents[2] / "public" / "js"
	files = [p for p in root.rglob("*") if p.suffix in (".vue", ".js")]
	assert files
	named = re.compile(r'import\s[^;"]*\{[^}]*\}\s*from\s*"[^"]*\.vue"')
	assert [p.name for p in files if named.search(p.read_text(encoding="utf-8"))] == []


def _chua_tra_ra(text):
	"""Tên khai trong `setup` mà template dùng nhưng `return` không có: Vue coi là trống, khối đó không bao giờ hiện."""
	template, _, script = text.partition("<script>")
	setup = script.partition("\tsetup(")[2]
	body, _, returned = setup.rpartition("\n\t\treturn {")
	found = re.findall(r'(?:v-[\w:.-]+|[:@#][\w:.-]+)="([^"]*)"|\{\{(.*?)\}\}', template)
	exprs = " ".join(x or y for x, y in found)
	exprs = re.sub(r"'[^']*'|\"[^\"]*\"", "", exprs)
	local = re.findall(r"^\t\tconst (\w+) = (?:computed|ref|reactive)\(", body, re.M)
	return [
		n
		for n in local
		if re.search(rf"(?<![\w.]){n}\b(?!:)", exprs) and not re.search(rf"(?<![\w.]){n}\b", returned)
	]


def test_YC17_31_ten_dung_trong_man_deu_duoc_tra_ra():
	root = Path(__file__).resolve().parents[2] / "public" / "js" / "nc_app"
	assert {
		p.name: names for p in root.rglob("*.vue") if (names := _chua_tra_ra(p.read_text(encoding="utf-8")))
	} == {}
	mau = '<template><p v-if="a">{{ b }}</p></template>\n<script>\nexport default {\n\tsetup() {\n\t\tconst a = computed(() => 1);\n\t\tconst b = ref(2);\n\t\treturn {\n\t\t\tb,\n\t\t};\n\t},\n};\n'
	assert _chua_tra_ra(mau) == ["a"]


def test_YC15_bao_thieu_cau_hinh_thi_co_nut_mo_tham_so():
	r = scenario("run_settings")
	assert r["admin"] == [True, False, False]
	assert r["finance"] == [False, False, False]
