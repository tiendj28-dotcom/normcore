"""NORM-116 đợt 1, 2: logic thuần của YC-01, YC-07, YC-09 và giao diện /nc của YC-03, YC-05, YC-08."""

import pytest

from normcore.library.extract import Page
from normcore.library.sections import split_sections
from normcore.procedure import ai_draft
from normcore.procedure.validation import section_errors, submit_errors, submit_warnings
from normcore.tests.unit.test_norm115_nc_small import scenario

MARK = "[Cần điền]"
LAYOUTS = (ai_draft.CLINICAL, ai_draft.LAB)


def _steps(layout):
	return [dict(s, step_id=f"S00{i}") for i, s in enumerate(ai_draft.skeleton_rows(layout).steps, 1)]


@pytest.mark.parametrize("layout", LAYOUTS)
def test_YC01_khung_chua_dien_bao_du_phan_va_buoc(layout):
	built = ai_draft.skeleton_rows(layout)
	errors = section_errors(built.sections, ai_draft.SECTION_KEYS)
	assert len(errors) == len(ai_draft.SECTION_KEYS)
	for title, error in zip(ai_draft.SECTION_KEYS.values(), errors, strict=True):
		assert error.startswith(f"Phần {title} còn ") and "\n" not in error
	steps = _steps(layout)
	marked = [e for e in submit_errors(steps, [], []) if MARK in e]
	assert marked == [f'Bước {s["step_id"]} ({s["step_title"]}) còn chỗ "{MARK}"' for s in steps]


@pytest.mark.parametrize("layout", LAYOUTS)
def test_YC01_dien_het_thi_khong_con_loi(layout):
	built = ai_draft.skeleton_rows(layout)
	filled = {k: (f"{v}\nKhông có" if v else "Không có") for k, v in built.sections.items()}
	assert section_errors(filled, {}) == []
	steps = [dict(s, description="Đã soạn", ai_suggested=0, phase="Thực hiện") for s in _steps(layout)]
	assert submit_errors(steps, [], []) == []


def test_YC01_khung_dang_html_va_cho_cham_dien_trong_phan():
	lines = ai_draft.SKELETON_SECTIONS["monitoring"].split("\n")
	for value in (
		"".join(f"<p>{x}</p>" for x in lines),
		"<br>".join(f"<b>{x}</b>" for x in lines),
		lines[0].replace("7.1. ", "7.1. <b>") + "</b>",
		"  " + lines[1] + " :\n\n",
	):
		assert section_errors({"m": value}, {"m": "Theo dõi"})[0].startswith("Phần Theo dõi còn trống"), value
	assert section_errors({"m": f"Đã có chữ. {MARK}"}, {"m": "Theo dõi"}) == [
		f'Phần Theo dõi còn chỗ "{MARK}"'
	]
	assert section_errors({"m": lines[0] + ": sốc phản vệ"}, {}) == []


def test_YC01_danh_sach_da_dat_khong_tinh_phan_chi_co_khung():
	built = ai_draft.skeleton_rows()
	empty = submit_warnings(built.sections, [], [], ai_draft.SECTION_KEYS)["empty_sections"]
	assert [e["key"] for e in empty] == list(ai_draft.SECTION_KEYS)


@pytest.mark.parametrize("layout", LAYOUTS)
def test_YC07_moi_buoc_cua_khung_la_cho_can_dien(layout):
	assert all(s["description"].startswith(MARK) for s in ai_draft.skeleton_rows(layout).steps)


def test_YC09_dan_chieu_xuong_dong_khong_thanh_dieu_moi():
	text = (
		"Điều 3. Phụ cấp phẫu thuật\nNgười làm việc quy định tại điểm b khoản 1\n"
		"Điều 3 Nghị định này được hưởng phụ cấp.\nĐiều 4: Phụ cấp trực\nNội dung."
	)
	got = split_sections([Page(1, text)], False)
	assert [s.section_no for s in got] == ["Điều 3", "Điều 4"]
	assert "Điều 3 Nghị định này được hưởng" in got[0].plain_text
	assert got[1].heading == "Phụ cấp trực"


def test_YC03_chuong_mo_dung_man_theo_trang_thai():
	r = scenario("bell_state")
	assert r["waiting"] == "#tk.xem/QT-1"
	assert r["returned"] == "#bs.soan/QT-2"
	assert r["assigned"] == "#tk.xem/QT-1"


def test_YC05_chi_khoa_duoc_gan_va_khong_treo_dong_dang_lay_nguon():
	r = scenario("new_procedure")
	assert r["department"] == "K1"
	assert "không thuộc khoa" in r["err"]
	assert "Đang lấy nguồn" not in r["aiMissing"]


def test_YC01_loi_phan_dan_ve_dung_cho():
	assert scenario("place") == ["phan-monitoring", "phan-monitoring", "buoc-S001"]
