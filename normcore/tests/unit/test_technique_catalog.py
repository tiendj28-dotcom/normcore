"""AMD-SVC2538-01, FR-SVC-012: danh mục kỹ thuật QĐ 2538 nạp từ tệp dữ liệu của app."""

from collections import Counter
from pathlib import Path

from normcore.procedure import technique_catalog as tc

DOCS_COPY = Path(__file__).resolve().parents[3] / "docs" / "data" / "qd2538-danh-muc-ky-thuat.csv"


def test_FR_SVC_012_du_9943_ky_thuat_ma_duy_nhat():
	rows = tc.read_rows()
	assert len(rows) == tc.EXPECTED_ROWS
	codes = [r["catalog_code"] for r in rows]
	assert len(set(codes)) == len(codes)
	assert sorted(r["moh_stt"] for r in rows) == list(range(1, tc.EXPECTED_ROWS + 1))


def test_FR_SVC_012_30_chuong_khop_phu_luc_1():
	rows = tc.read_rows()
	assert {r["chapter"] for r in rows} == {tc.chapter_code(no) for no, _ in tc.CHAPTERS}
	assert [no for no, _ in tc.CHAPTERS] == list(range(1, 31))
	assert Counter(r["chapter"] for r in rows)["30"] == 36


def test_FR_SVC_014_vi_du_ma_1_1():
	row = next(r for r in tc.read_rows() if r["catalog_code"] == "1.1")
	assert row == {
		"catalog_code": "1.1",
		"chapter": "1",
		"chapter_stt": 1,
		"moh_stt": 1,
		"technique_name": "Phẫu thuật xử lý vết thương da đầu phức tạp",
		"legacy_codes": "10.1",
		"pttt_class": "P1",
	}


def test_FR_SVC_012_ma_1_10_khac_1_1():
	by_code = {r["catalog_code"]: r for r in tc.read_rows()}
	assert by_code["1.10"]["moh_stt"] == 10
	assert by_code["1.1"]["technique_name"] != by_code["1.10"]["technique_name"]


def test_FR_SVC_012_phan_loai_pttt_hop_le_va_ten_vua_truong():
	rows = tc.read_rows()
	assert {r["pttt_class"] for r in rows} <= set(tc.PTTT_CLASSES) | {""}
	assert max(len(r["technique_name"]) for r in rows) <= 255


def test_ban_sao_trong_app_trung_ban_trong_docs():
	if DOCS_COPY.exists():
		assert DOCS_COPY.read_bytes() == tc.DATA_FILE.read_bytes()


def test_looks_like_catalog_code():
	assert tc.looks_like_catalog_code("1.1")
	assert tc.looks_like_catalog_code(" 30.36 ")
	assert not tc.looks_like_catalog_code("GLU")
	assert not tc.looks_like_catalog_code("DV-1.1")
	assert not tc.looks_like_catalog_code("")
	assert not tc.looks_like_catalog_code(None)


# ---- REF-12, AMD-QTKT-01: danh mục tập QTKT của Bộ ----
def test_REF_12_danh_muc_tap_qtkt():
	from normcore.procedure import moh_guidelines as g

	rows = g.read_rows()
	assert len(rows) == 122 and len({r["stt"] for r in rows}) == 122
	than_kinh = [v["so_qd"] for v in g.volumes_for_chapter(1)]
	assert than_kinh == ["2480/QĐ-BYT", "2481/QĐ-BYT", "2482/QĐ-BYT", "2483/QĐ-BYT"]
	assert [v["so_qd"] for v in g.volumes_for_chapter("3")] == ["3375/QĐ-BYT", "3376/QĐ-BYT", "1035/QĐ-BYT"]
	# chương 14: bỏ QĐ đính chính 3142
	assert "3142/QĐ-BYT" not in [v["so_qd"] for v in g.volumes_for_chapter(14)]
	# chương chưa có loạt mới (4 Tiêu hóa) thì trả QĐ cũ
	assert {v["loat"] for v in g.volumes_for_chapter(4)} == {"cu"}
	assert g.volumes_for_chapter(22) == [] and g.volumes_for_chapter("") == []
