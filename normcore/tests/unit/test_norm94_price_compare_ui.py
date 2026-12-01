"""NORM-94 YC-06 (SCR-DSK-026): Bàn so sánh giá tự bật giá hiệu chỉnh, hiện giá gốc cạnh giá hiệu chỉnh."""

import unittest
from pathlib import Path

VUE = (Path(__file__).resolve().parents[2] / "public" / "js" / "price_compare" / "PriceCompare.vue").read_text(
	encoding="utf-8"
)


class TestPriceCompareCpiUi(unittest.TestCase):
	def test_YC06_tu_bat_khi_co_chi_so(self):
		self.assertIn("this.data.cpi.available", VUE)
		self.assertIn("adjustedDecided", VUE)
		self.assertIn("this.useAdjusted = true", VUE)

	def test_YC06_o_chon_vo_hieu_khi_thieu_chi_so(self):
		self.assertIn(':disabled="!cpiAvailable"', VUE)
		self.assertIn("No price index for the costing month; original prices are used", VUE)

	def test_YC06_cot_gia_goc_va_ghi_chu_thang(self):
		for s in ("Median (adjusted)", "Median (original)", "Adjusted to CPI of {0} ({1})", "r.raw.median"):
			self.assertIn(s, VUE)
		self.assertIn("Index (effective → costing)", VUE)
