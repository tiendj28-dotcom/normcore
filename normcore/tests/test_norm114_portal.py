"""NORM-114 T02, T03: nc_portal.get_boot và trang /nc (TD mục 3 tiêu chí 1, 3)."""

import frappe
from frappe.tests.utils import FrappeTestCase

from normcore.api import nc_portal
from normcore.tests.utils import make_user
from normcore.www import nc as nc_page


class TestNcPortal(FrappeTestCase):
	def tearDown(self):
		frappe.set_user("Administrator")

	def test_guest_khong_vao_duoc(self):
		frappe.set_user("Guest")
		with self.assertRaises(frappe.PermissionError):
			nc_portal.get_boot()

	def test_auditor_chi_doc(self):
		u = make_user("n114.auditor@example.com", "NC Auditor")
		frappe.set_user(u)
		boot = nc_portal.get_boot()
		self.assertTrue(boot["read_only"])
		self.assertEqual([p["key"] for p in boot["personas"]], ["ks"])

	def test_finance_mot_vai_khong_chi_doc(self):
		u = make_user("n114.finance@example.com", "NC Finance")
		frappe.set_user(u)
		boot = nc_portal.get_boot()
		self.assertFalse(boot["read_only"])
		self.assertEqual([p["key"] for p in boot["personas"]], ["tc"])
		self.assertEqual(boot["personas"][0]["home"], "tc.nay")

	def test_administrator_12_vai(self):
		self.assertEqual(len(nc_portal.get_boot()["personas"]), 12)

	def test_trang_nc_khach_chuyen_huong(self):
		frappe.set_user("Guest")
		with self.assertRaises(frappe.Redirect):
			nc_page.get_context(frappe._dict())
		self.assertEqual(frappe.local.flags.redirect_location, "/login?redirect-to=/nc")

	def test_normcore_home_dan_toi_trang_nc(self):
		from frappe.website.path_resolver import resolve_path

		self.assertEqual(resolve_path("normcore/home"), "nc")

	def test_normcore_home_khach_quay_lai_dung_dia_chi(self):
		old = getattr(frappe.local, "request", None)
		self.addCleanup(setattr, frappe.local, "request", old)
		frappe.set_user("Guest")
		for path, target in (
			("/normcore/home", "/normcore/home"),
			("/normcore/home/", "/normcore/home"),
			("/nc", "/nc"),
			("//evil.example/x", "/nc"),
		):
			frappe.local.request = frappe._dict(path=path)
			with self.assertRaises(frappe.Redirect):
				nc_page.get_context(frappe._dict())
			self.assertEqual(frappe.local.flags.redirect_location, "/login?redirect-to=" + target)

	def test_trang_nc_da_dang_nhap(self):
		ctx = nc_page.get_context(frappe._dict())
		self.assertIn('"personas"', ctx.nc_boot)
		self.assertTrue(ctx.csrf_token)
		html = frappe.render_template("normcore/www/nc.html", ctx)
		self.assertIn('id="nc-app"', html)
		self.assertIn("nc_app.bundle.", html)
		self.assertNotIn("Afghanistan", html)
