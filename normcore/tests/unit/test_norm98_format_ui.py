"""NORM-98: lớp hiển thị số, tiền, ngày (nc_format.js) và các trang không còn định dạng cứng."""

import json
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
JS = (ROOT / "public" / "js" / "nc_format.js").read_text(encoding="utf-8")


def _sources():
	for ext in ("*.js", "*.vue"):
		for p in ROOT.rglob(ext):
			s = str(p)
			if "node_modules" in s or "/dist/" in s or "/public/dist" in s or p.name.endswith(".min.js"):
				continue
			yield p


class TestNcFormat(unittest.TestCase):
	def test_NORM98_nc_format_ham(self):
		for fn in ("money", "num", "date", "currency_decimals"):
			self.assertRegex(JS, rf"normcore\.fmt\.{fn}\s*=")

	def test_NORM98_nc_format_boc_formatter_currency(self):
		self.assertIn("frappe.form.formatters.Currency = function", JS)
		self.assertIn("orig.call(this, value", JS)

	def test_NORM98_nc_format_dang_ky_hook(self):
		reg = json.loads((ROOT / "hook_registry" / "NORM-98.json").read_text(encoding="utf-8"))
		self.assertIn("/assets/normcore/js/nc_format.js", reg["app_include_js"])
		self.assertIn("normcore.core.locale_vn.apply", reg["after_install"])
		from normcore.core import hook_registry

		self.assertIn("/assets/normcore/js/nc_format.js", hook_registry.load()["app_include_js"])

	def test_NORM98_nc_format_khong_html(self):
		self.assertNotIn("frappe.format(", JS)

	def test_NORM98_sensitivity_money(self):
		t = (ROOT / "public" / "js" / "sensitivity" / "Sensitivity.vue").read_text(encoding="utf-8")
		self.assertRegex(t, r"money\(v\)\s*\{\s*return format_currency\(v \|\| 0, [^)]*currency_decimals")
		self.assertIn("normcore.fmt.num(", t)

	def test_NORM98_price_compare_money(self):
		t = (ROOT / "public" / "js" / "price_compare" / "PriceCompare.vue").read_text(encoding="utf-8")
		self.assertIn("normcore.fmt.money(", t)
		self.assertIn("normcore.fmt.date(", t)
		self.assertNotIn("frappe.format(", t)

	def test_NORM98_khong_dinh_dang_cung(self):
		bad = [
			str(p.relative_to(ROOT)) for p in _sources() if "toLocaleString(" in p.read_text(encoding="utf-8")
		]
		self.assertEqual(bad, [])
		vue = [
			p.name
			for p in _sources()
			if p.suffix == ".vue" and "frappe.format(" in p.read_text(encoding="utf-8")
		]
		self.assertEqual(vue, [])

	def test_NORM98_format_currency_mac_dinh_currency(self):
		"""format_currency(v) thiếu currency (nc_benchmark_price.js, bị test FEAT-027 khóa) vẫn ra "1.970 đ"."""
		self.assertIn("window.format_currency = function", JS)
		self.assertIn("currency_decimals(cur)", JS)
