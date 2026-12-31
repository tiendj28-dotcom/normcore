"""NORM-115 Đợt 2, 3: logic thuần của giá hiện hành (T10), khung xét nghiệm (G31), đơn vị đơn giá (C4)."""

import unittest
from decimal import Decimal

from normcore.benchmark import proposal as pr
from normcore.core import nc_personas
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


def test_N2_moi_buoc_cua_khung_co_mo_ta():
	for layout in (ai_draft.LAB, ai_draft.CLINICAL):
		assert all(s["description"].strip() for s in ai_draft.skeleton_rows(layout).steps)


def test_N2_buoc_ai_thieu_mo_ta_danh_dau_can_dien_va_canh_bao():
	steps = [
		{"phase": "Thực hiện", "step_title": "Nhuộm", "description": " "},
		{"phase": "Kết thúc", "step_title": "Trả kết quả", "description": "Ghi sổ."},
	]
	draft = ai_draft.parse_draft({"sections": {}, "steps": steps})
	assert [s["description"] for s in draft.steps] == [ai_draft.MISSING_DESCRIPTION, "Ghi sổ."]
	assert [w for w in draft.warnings if "chưa ghi mô tả" in w] == [
		'Bước 1: AI chưa ghi mô tả, đã đánh dấu "[Cần điền]"; cần soạn thêm.'
	]


def test_T10_tac_dong_doanh_thu():
	assert pr.revenue_impact(120000, 150000, 1000) == Decimal(30000000)
	assert pr.revenue_impact(150000, 120000, 10) == Decimal(-300000)
	assert pr.revenue_impact(None, 150000, 1000) is None
	assert pr.revenue_impact(120000, 150000, None) is None
	assert pr.revenue_impact(120000, 150000, 0) == 0


class TestAdminSeesAll(unittest.TestCase):
	"""ASM-NORM115-23: NC Admin xem đủ 12 vai; vai không có quyền ghi thì `view_only`."""

	def _map(self, roles, admin=False):
		return {x["key"]: x["view_only"] for x in nc_personas.visible_personas(roles, admin)}

	def test_nc_admin_12_vai(self):
		out = self._map(["NC Admin"])
		self.assertEqual(len(out), 12)
		self.assertEqual({k for k, v in out.items() if not v}, {"qt", "nl", "vb"})

	def test_nc_admin_kiem_vai_khac_thi_vai_do_khong_chi_xem(self):
		self.assertFalse(self._map(["NC Admin", "NC Finance"])["tc"])

	def test_vai_khac_giu_nguyen(self):
		self.assertEqual(self._map(["NC Finance"]), {"tc": False})
		self.assertEqual(self._map(["NC Auditor"]), {"ks": False})
		self.assertEqual(self._map([]), {})

	def test_quan_tri_he_thong_khong_chi_xem(self):
		self.assertEqual(set(self._map([], True).values()), {False})
