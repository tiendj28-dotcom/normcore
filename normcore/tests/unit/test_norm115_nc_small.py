"""NORM-115 T71: các mục không gấp ở giao diện /nc (N6, N8, N12, N15, N18, C12), chạy mã thật trong Node."""

import json
import unittest
from pathlib import Path

from normcore.tests.unit.test_norm115_nc_leave import run_scenario

HARNESS = Path(__file__).resolve().parent / "js" / "nc_small_harness.js"


def scenario(name):
	return run_scenario(name, HARNESS)


class TestSmallItems(unittest.TestCase):
	def test_N6_tim_kiem_mo_dung_man_theo_loai_ban_ghi(self):
		r = scenario("search")
		self.assertIn("bs.dm", r["norm"])
		self.assertIn("tc.tg.kq", r["run"])
		self.assertIn("bs.soan", r["procedure"])
		self.assertIn("tc.gia.pa", r["price"])
		self.assertEqual(r["persona"], "gd")

	def test_G33_xac_nhan_nhieu_dong_goi_dung_bo_va_dong(self):
		r = scenario("confirm_lines")
		want = [{"norm_set": "DM-1", "line_id": x} for x in ("L001", "L002")]
		self.assertEqual(r["sent"], want, r["note"])

	def test_FR_NORM_026_dong_theo_ca_xac_nhan_bang_ham_rieng(self):
		r = scenario("confirm_per_case")
		self.assertEqual(r["sent"], [["confirm_line", "L001"], ["confirm_allowance_line", "L002"]], r["note"])

	def test_N1_them_buoc_khong_mat_chu_chua_luu(self):
		self.assertEqual(scenario("add_step"), {"sent": 1, "steps": 1, "kept": "chữ gõ dở"})

	def test_L4_tach_dong_thap_do_lam_tron(self):
		r = scenario("below")
		self.assertEqual(r["both"], "1 dòng dưới giá thành, 2 dòng thấp hơn giá thành do làm tròn")
		self.assertEqual(r["rounding"], "1 dòng thấp hơn giá thành do làm tròn")
		self.assertEqual(r["none"], "")

	def test_N8_dong_ho_dang_chay_thi_hoi_truoc_khi_sang_buoc(self):
		r = scenario("clock")
		self.assertEqual(r["free"], [1, False])  # đồng hồ không chạy thì đi luôn
		self.assertEqual(r["held"], [0, True])
		self.assertTrue(r["lack"])
		self.assertTrue(r["running"])
		self.assertEqual(r["after"], [1, False, False], r["note"])
		self.assertEqual(len(r["saved"]), 1)
		line = r["saved"][0][0]
		self.assertEqual((line["step_id"], line["job_title"], line["labor_minutes"]), ("S1", "DD", 1.5))

	def test_N12_dien_san_phut_va_neu_het_o_thieu(self):
		r = scenario("norm_line")
		self.assertEqual((r["uom"], r["cleared"], r["again"]), ("phút", "", "phút"))
		for word in ("nguồn lực", "định mức", "đơn vị", "căn cứ"):
			self.assertIn(word, r["missing"])

	def test_N15_so_dem_khop_nhan_tung_dong(self):
		r = scenario("runs")
		self.assertEqual(r["kinds"], ["warn", "error", "ok", "warn"])
		self.assertEqual(dict(r["groups"]), {"error": 1, "warn": 2, "ok": 1})

	def test_N18_hop_ban_hanh_co_ket_luan_hoi_dong(self):
		self.assertEqual(scenario("publish")["conclusion"]["text"], "Đạt")

	def test_thong_bao_dong_khi_doi_man(self):
		self.assertFalse(scenario("bell")["open"])

	def test_hoi_dong_chi_thu_ky_thay_cho_ban_quyet_dinh(self):
		r = scenario("council")
		self.assertNotIn("bạn quyết định", r["member"])
		self.assertIn("bạn quyết định", r["secretary"])

	def test_C12_bo_ma_noi_bo_va_ma_ngau_nhien(self):
		r = scenario("text")
		self.assertEqual(r["rule"], "Quy tắc: đổi mặt hàng")
		self.assertEqual(r["parens"], "Loại chi phí tạm")
		self.assertEqual(r["keep"], "Ống (5 ml)")
		self.assertEqual((r["hash"], r["code"]), (True, False))
		self.assertEqual(r["missing"], '"K9" không tồn tại trong danh mục Khoa')
		self.assertEqual(r["type"], "Dịch vụ kỹ thuật")
		self.assertNotEqual(r["option"], "ON_COST")
		self.assertNotIn("BR-ADJ", r["adj"])
		self.assertEqual(r["other"], "Khác")

	def test_C12_mo_ta_truong_khong_mang_ma_lua_chon(self):
		root = Path(__file__).resolve().parents[2]
		for path, words in (
			(
				"nc_costing/doctype/nc_allocation_rule/nc_allocation_rule.json",
				("HEADCOUNT", "AREA", "REVENUE"),
			),
			("nc_ai/doctype/nc_ai_settings/nc_ai_settings.json", ("NC Admin",)),
		):
			fields = json.loads((root / path).read_text(encoding="utf-8"))["fields"]
			for f in fields:
				for w in words:
					self.assertNotIn(w, f.get("description") or "", f["fieldname"])

	def test_N13_noi_ro_khi_chi_khop_noi_dung(self):
		r = scenario("sources")
		self.assertEqual(r["none"], [False, "huyết áp"])
		self.assertEqual((r["content"][0], r["mixed"][0]), (True, False))
