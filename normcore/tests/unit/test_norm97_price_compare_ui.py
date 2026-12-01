"""NORM-97 (SCR-DSK-026): cảnh báo rõ khi thiếu chỉ số giá tháng tính giá, hiển thị nhãn hiệu chỉnh."""

import csv
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
VUE = (ROOT / "public" / "js" / "price_compare" / "PriceCompare.vue").read_text(encoding="utf-8")
CSV = ROOT / "translations" / "vi.d" / "NORM-97.csv"


class TestNORM97PriceCompareUi(unittest.TestCase):
	def test_NORM97_khoi_canh_bao_role_alert(self):
		self.assertIn('class="alert alert-warning', VUE)
		self.assertIn('role="alert"', VUE)
		self.assertIn("data.cpi && data.cpi.warning", VUE)
		self.assertIn("Reference prices are not CPI-adjusted", VUE)

	def test_NORM97_lien_ket_nhap_chi_so_theo_quyen(self):
		self.assertIn('frappe.model.can_create("NC CPI Index")', VUE)
		self.assertIn("/app/nc-cpi-index/new?month=", VUE)
		self.assertIn("Enter price index for {0}", VUE)

	def test_NORM97_hien_thi_nhan(self):
		self.assertIn("data.cpi.label", VUE)
		self.assertIn(':title="r.adjustment_label"', VUE)
		self.assertIn("detail.stats.adjustment_label", VUE)

	def test_NORM97_ban_dich_vi(self):
		rows = {r[0]: r[1] for r in csv.reader(CSV.open(encoding="utf-8")) if r}
		for key in ("Reference prices are not CPI-adjusted", "Enter price index for {0}"):
			self.assertIn(key, rows)
			self.assertTrue(rows[key])
