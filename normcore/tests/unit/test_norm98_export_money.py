"""NORM-98: ô tiền trong Excel hiện không phần lẻ, giá trị ô giữ nguyên (NFR-LOC-001)."""

import unittest
from decimal import Decimal as D

from normcore.exports import annex as a
from normcore.exports import price_comparison as pc
from normcore.tests.unit.test_exports_annex import data, svc, wb_of


class TestExportMoney(unittest.TestCase):
	def test_NORM98_hang_so_dinh_dang_tien(self):
		self.assertEqual(a.MONEY_FMT, "#,##0")
		self.assertEqual(pc.MONEY_FMT, "#,##0")

	def test_NORM98_annex_money_khong_phan_le(self):
		d = data(svc("A", full_cost=D("287745.46"), calculated_price=D("287745.46")))
		found = []
		for fn in (a.build_annex_ii, a.build_annex_iii, a.build_annex_iv, a.build_annex_v):
			ws = wb_of(fn(d)).worksheets[0]
			for row in ws.iter_rows():
				for c in row:
					if isinstance(c.value, (int, float, D)) and abs(float(c.value) - 287745.46) < 1e-6:
						found.append(c.number_format)
		self.assertTrue(found, "không thấy ô tiền 287745.46")
		self.assertTrue(all(f == "#,##0" for f in found), found)


class TestGhiChuLech(unittest.TestCase):
	def test_NORM98_ghi_chu_lech_kieu_viet(self):
		s = svc("A", direct_labor=D("1234.56"), full_cost=D("1"))
		rows = a.annex_rows_ii(s)
		notes = [r[4] for r in rows if str(r[4]).startswith("Lệch")]
		self.assertTrue(notes)
		self.assertNotRegex(notes[0], r"\d,\d{3}\.\d")
		self.assertRegex(notes[0], r"\d\.\d{3},\d{2}|\d+,\d{2}")

	def test_NORM98_ghi_chu_chenh_kieu_viet(self):
		s = svc("A", full_cost=D("1"))
		note = a.annex_rows_iii(s)[-1]
		self.assertTrue(str(note).startswith("Chênh"), note)
		self.assertNotRegex(note, r"\d,\d{3}\.\d")
