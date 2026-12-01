"""NORM-98: cấu hình định dạng số, tiền, ngày theo Việt Nam (NFR-LOC-001, H-05)."""

import frappe
from frappe.tests.utils import FrappeTestCase

from normcore.core import locale_vn


class TestLocaleVN(FrappeTestCase):
	def setUp(self):
		frappe.set_user("Administrator")
		locale_vn.apply()

	def test_NORM98_system_settings(self):
		ss = frappe.get_single("System Settings")
		self.assertEqual(ss.number_format, "#.###,##")
		self.assertEqual(ss.date_format, "dd/mm/yyyy")
		self.assertEqual(ss.currency, "VND")
		self.assertFalse(ss.currency_precision)
		self.assertEqual(int(ss.use_number_format_from_currency or 0), 0)
		self.assertEqual(frappe.db.get_default("number_format"), "#.###,##")

	def test_NORM98_currency_vnd(self):
		c = frappe.get_doc("Currency", "VND")
		self.assertEqual(int(c.enabled), 1)
		self.assertEqual(c.symbol, "đ")
		self.assertEqual(int(c.symbol_on_right), 1)
		self.assertEqual(c.number_format, "#.###")

	def test_NORM98_tao_vnd_khi_chua_co(self):
		# đổi tên tạm thời không khả thi (link); kiểm nhánh tạo qua hàm riêng
		self.assertTrue(callable(locale_vn.ensure_currency))
		frappe.db.savepoint("norm98")
		try:
			ss = frappe.get_single("System Settings")
			ss.currency = None
			ss.flags.ignore_permissions = True
			ss.flags.ignore_mandatory = True
			ss.save()
			frappe.delete_doc("Currency", "VND", force=True, ignore_permissions=True, ignore_missing=True)
			self.assertFalse(frappe.db.exists("Currency", "VND"))
			locale_vn.apply()
			self.assertEqual(frappe.db.get_value("Currency", "VND", "symbol"), "đ")
			self.assertEqual(frappe.db.get_single_value("System Settings", "currency"), "VND")
		finally:
			frappe.db.rollback(save_point="norm98")

	def test_NORM98_apply_site_moi_chua_co_ngon_ngu(self):
		frappe.db.savepoint("norm98b")
		try:
			frappe.db.set_single_value("System Settings", {"language": "", "time_zone": ""})
			locale_vn.apply()
			self.assertEqual(frappe.db.get_single_value("System Settings", "number_format"), "#.###,##")
		finally:
			frappe.db.rollback(save_point="norm98b")

	def test_NORM98_apply_lap_lai(self):
		locale_vn.apply()
		locale_vn.apply()
		self.assertEqual(frappe.db.get_single_value("System Settings", "number_format"), "#.###,##")
		self.assertEqual(frappe.db.get_value("Currency", "VND", "number_format"), "#.###")

	def test_NORM98_do_chinh_xac_luu_giu_2(self):
		for dt, fn in (("NC Service Cost", "full_cost"), ("NC Equipment", "annual_maintenance_cost")):
			self.assertEqual(int(frappe.new_doc(dt).precision(fn)), 2, f"{dt}.{fn}")
		from frappe.utils import flt

		self.assertEqual(flt(1970.39, 2), 1970.39)

	def test_NORM98_dinh_dang_may_chu(self):
		from frappe.utils import fmt_money, formatdate

		self.assertEqual(formatdate("2026-12-01"), "01/12/2026")
		self.assertEqual(fmt_money(1234567.5, currency=None), "1.234.567,50")
