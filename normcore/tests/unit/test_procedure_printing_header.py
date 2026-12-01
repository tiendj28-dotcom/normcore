"""Header PDF quy trình (NORM-95, FR-PROC-010): phát hiện mã Jinja và dựng header đơn vị."""

import json
import unittest
from pathlib import Path

from normcore.procedure import printing


class TestHeader(unittest.TestCase):
	def test_has_template_code_co_ma(self):
		for s in ("{% set a = 1 %}", "x {{ doc.company }}", "{# ghi chú #}"):
			with self.subTest(s=s):
				self.assertIs(printing.has_template_code(s), True)

	def test_has_template_code_khong_ma(self):
		for s in ("", None, "<b>Bệnh viện</b>", "{ một ngoặc }"):
			with self.subTest(s=s):
				self.assertIs(printing.has_template_code(s), False)

	def test_facility_header_trong(self):
		self.assertEqual(printing.facility_header(None, None), "")
		self.assertEqual(printing.facility_header("", "  "), "")

	def test_facility_header_escape_ten(self):
		h = printing.facility_header("<script>x</script>", None)
		self.assertNotIn("<script>", h)
		self.assertIn("&lt;script&gt;", h)
		self.assertIn("nc-facility", h)

	def test_facility_header_chi_ten_va_chi_logo(self):
		self.assertNotIn("<img", printing.facility_header("BV N95", None))
		h = printing.facility_header(None, "/files/n95_logo.png")
		self.assertIn('src="/files/n95_logo.png"', h)
		self.assertIn("max-height:60px", h)
		both = printing.facility_header("BV N95", "/files/n95_logo.png")
		self.assertIn("BV N95", both)
		self.assertIn("<img", both)

	def test_nc_settings_co_truong_thong_tin_don_vi(self):
		p = Path(__file__).parents[2] / "nc_core/doctype/nc_settings/nc_settings.json"
		d = json.loads(p.read_text(encoding="utf-8"))
		f = {x["fieldname"]: x for x in d["fields"]}
		self.assertEqual(f["facility_section"]["fieldtype"], "Section Break")
		self.assertEqual(
			(f["facility_name"]["fieldtype"], f["facility_name"]["label"]), ("Data", "Tên đơn vị")
		)
		self.assertEqual(
			(f["facility_logo"]["fieldtype"], f["facility_logo"]["label"]), ("Attach Image", "Logo đơn vị")
		)
		self.assertEqual(d["field_order"][:3], ["facility_section", "facility_name", "facility_logo"])
