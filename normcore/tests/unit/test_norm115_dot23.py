"""NORM-115 Đợt 2, 3: logic thuần của giá hiện hành (T10), khung xét nghiệm (G31), đơn vị đơn giá (C4)."""

from decimal import Decimal

from normcore.benchmark import proposal as pr
from normcore.procedure import ai_draft

HIST = [
	{"price_category": "KCB", "price": 100000, "effective_date": "2025-01-01", "price_proposal": "PA-1"},
	{"price_category": "KCB", "price": 120000, "effective_date": "2026-01-01", "price_proposal": "PA-2"},
	{"price_category": "KCB", "price": 150000, "effective_date": "2027-01-01", "price_proposal": "PA-3"},
	{"price_category": "TN", "price": 999000, "effective_date": "2026-06-01", "price_proposal": "PA-4"},
]


def test_T10_gia_hien_hanh_la_dong_cung_loai_gan_nhat_da_ap_dung():
	assert pr.current_price(HIST, "KCB", "2026-12-30")["price"] == 120000
	assert pr.current_price(HIST, "KCB", "2027-01-01")["price"] == 150000


def test_T10_khong_tinh_dong_do_chinh_phuong_an_ghi():
	assert pr.current_price(HIST, "KCB", "2026-12-30", proposal="PA-2")["price"] == 100000


def test_T10_chua_co_gia_thi_khong_co_so():
	assert pr.current_price([], "KCB", "2026-12-30") is None
	assert pr.current_price(HIST, "KCB", "2024-01-01") is None
	assert pr.price_change(None, 100) == {"diff_vs_current": None, "diff_vs_current_pct": None}
	assert pr.price_change(0, 100) == {"diff_vs_current": None, "diff_vs_current_pct": None}


def test_T10_phan_tram_thay_doi():
	assert pr.price_change(120000, 130000) == {
		"diff_vs_current": Decimal(10000),
		"diff_vs_current_pct": Decimal("8.33"),
	}
	assert pr.price_change(120000, 90000)["diff_vs_current_pct"] == Decimal("-25.00")


def test_G31_nhom_xet_nghiem_dung_mau_xet_nghiem():
	assert ai_draft.skeleton_layout(1, "Hóa sinh") == ai_draft.LAB
	assert ai_draft.skeleton_layout(1, "Chẩn đoán hình ảnh") == ai_draft.CLINICAL
	assert ai_draft.skeleton_layout(0, "Hóa sinh") == ai_draft.CLINICAL
	assert ai_draft.skeleton_layout(1, None) == ai_draft.CLINICAL


def test_G31_khung_xet_nghiem_co_buoc_thuc_hien_va_khong_noi_nguoi_benh():
	r = ai_draft.skeleton_rows(ai_draft.LAB)
	assert [s["phase"] for s in r.steps] == ["Thực hiện", "Kết thúc"]
	assert len(r.resources) == 2 and all(s["ai_suggested"] == 1 for s in r.steps)
	assert set(r.sections) == set(ai_draft.SECTION_KEYS)
	text = " ".join([*r.sections.values(), *(s["step_title"] + s["description"] for s in r.steps)])
	assert "người bệnh" not in text.lower()
	assert len(r.citations) == len(ai_draft.SECTION_KEYS) + 2
