"""NORM-115 T08 (L6): cơ cấu giá thành cộng 100% và nhãn tiếng Việt."""

from normcore.costing import explanation as ex


def test_co_phan_bo_cong_du_100():
	rows = ex.structure_rows([("LABOR", 60), ("DRUG", 20), ("SUPPLY", 0)], 20, 100)
	assert [r["component"] for r in rows] == ["LABOR", "DRUG", "ALLOCATION"]
	assert rows[-1]["label"] == "Chi phí phân bổ"
	assert round(sum(r["share_pct"] for r in rows), 2) == 100.0
	assert round(sum(r["amount"] for r in rows), 2) == 100.0


def test_khong_phan_bo_khong_them_dong():
	rows = ex.structure_rows([("LABOR", 50), ("DRUG", 50)], 0, 100)
	assert [r["component"] for r in rows] == ["LABOR", "DRUG"]


def test_gia_thanh_bang_0():
	assert ex.structure_rows([("LABOR", 5)], 0, 0)[0]["share_pct"] == 0


def test_nhan_vn_khong_con_ma():
	for r in ex.structure_rows([("LABOR", 1), ("DRUG", 1), ("EQUIPMENT", 1)], 1, 4):
		assert r["label"] != r["component"]


def test_basis_label():
	assert ex.basis_label("Cấp 2 · LABOR_MIN") == "Cấp 2 · Phút nhân công"
	assert ex.basis_label("Cấp 1 · KHAC") == "Cấp 1 · KHAC"
	assert ex.basis_label("Bấm giờ") == "Bấm giờ"
	assert ex.basis_label(None) is None
	assert ex.component_label("LABOR") == "Nhân công"
	assert ex.component_label("Xyz") == "Xyz"
