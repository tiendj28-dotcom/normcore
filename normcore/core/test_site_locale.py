"""NORM-99 (H-04, NFR-USE-001): ngôn ngữ hệ thống tiếng Việt, khách theo ngôn ngữ hệ thống."""

import frappe
from frappe.tests.utils import FrappeTestCase
from frappe.utils import set_request

from normcore.core import site_locale

_KEYS = ("language", "app_name")


class SiteLocaleBase(FrappeTestCase):
	def setUp(self):
		frappe.set_user("Administrator")
		self._ss = {k: frappe.db.get_single_value("System Settings", k) for k in _KEYS}
		self._ws_app = frappe.db.get_single_value("Website Settings", "app_name")
		self._lang = frappe.db.get_default("lang")
		self._vi_enabled = frappe.db.get_value("Language", "vi", "enabled")

	def tearDown(self):
		frappe.set_user("Administrator")
		for k, v in self._ss.items():
			frappe.db.set_single_value("System Settings", k, v)
		frappe.db.set_single_value("Website Settings", "app_name", self._ws_app)
		frappe.db.set_default("lang", self._lang)
		frappe.db.set_value("Language", "vi", "enabled", self._vi_enabled)
		frappe.clear_cache()
		frappe.local.lang = "vi"
		frappe.db.rollback()

	def _site(self, language="en", app_name=None, ws_app_name=None):
		frappe.db.set_single_value("System Settings", "language", language)
		frappe.db.set_single_value("System Settings", "app_name", app_name)
		frappe.db.set_single_value("Website Settings", "app_name", ws_app_name)
		frappe.db.set_default("lang", language)
		frappe.clear_cache()


class TestPatch(SiteLocaleBase):
	def test_NORM99_patch_dat_vi(self):
		from normcore.patches import set_system_language_vi

		self._site("en")
		set_system_language_vi.execute()
		self.assertEqual(frappe.db.get_single_value("System Settings", "language"), "vi")
		self.assertEqual(frappe.db.get_default("lang"), "vi")
		self.assertEqual(frappe.db.get_single_value("System Settings", "app_name"), "Normcore")
		self.assertEqual(frappe.db.get_value("Language", "vi", "enabled"), 1)

	def test_NORM99_patch_chay_lai_giu_app_name(self):
		self._site("en", app_name="BV An Bình")
		first = site_locale.ensure_site_language()
		second = site_locale.ensure_site_language()
		self.assertEqual(first["language"], ("en", "vi"))
		self.assertEqual(second["language"], ("vi", "vi"))
		self.assertEqual(frappe.db.get_single_value("System Settings", "app_name"), "BV An Bình")
		self.assertEqual(second["app_name"][0], second["app_name"][1])

	def test_NORM99_app_name_website_settings_duoc_giu(self):
		self._site("en", ws_app_name="BV Website")
		site_locale.ensure_site_language()
		self.assertFalse(frappe.db.get_single_value("System Settings", "app_name"))


class TestGuest(SiteLocaleBase):
	def _guest(self, path="/login", headers=None, cookie=None):
		frappe.set_user("Guest")
		kw = {"method": "GET", "path": path, "headers": headers or {}}
		if cookie:
			kw["headers"] = {**kw["headers"], "Cookie": cookie}
		set_request(**kw)
		frappe.local.lang = frappe.translate.get_language()

	def test_NORM99_khach_accept_language_en_dung_vi(self):
		self._site("vi")
		self._guest(headers={"Accept-Language": "en-US,en;q=0.9"})
		self.assertNotEqual(frappe.local.lang, "vi")  # hành vi gốc của Frappe: theo trình duyệt (en-US)
		site_locale.guest_language()
		self.assertEqual(frappe.local.lang, "vi")

	def test_NORM99_khach_tu_chon_giu_nguyen(self):
		self._site("vi")
		self._guest(headers={"Accept-Language": "en-US"}, cookie="preferred_language=en")
		site_locale.guest_language()
		self.assertEqual(frappe.local.lang, "en")
		self._guest(path="/login?_lang=en", headers={"Accept-Language": "en-US"})
		frappe.form_dict._lang = "en"
		frappe.local.lang = "en"
		site_locale.guest_language()
		self.assertEqual(frappe.local.lang, "en")
		frappe.form_dict.pop("_lang", None)

	def test_NORM99_nguoi_dung_dang_nhap_khong_doi(self):
		self._site("vi")
		set_request(method="GET", path="/app", headers={"Accept-Language": "en-US"})
		frappe.set_user("Administrator")
		frappe.local.lang = "en"
		site_locale.guest_language()
		self.assertEqual(frappe.local.lang, "en")

	def test_NORM99_khong_co_request_khong_lam_gi(self):
		self._site("vi")
		frappe.local.lang = "en"
		frappe.local.request = None
		site_locale.guest_language()
		self.assertEqual(frappe.local.lang, "en")
		frappe.local.lang = "vi"

	def test_NORM99_tieu_de_trang_dang_nhap(self):
		self._site("vi")
		frappe.local.lang = "vi"
		ctx = frappe._dict(path="login", title="Login")
		self.assertEqual(site_locale.translate_login_title(ctx).title, frappe._("Login"))
		other = frappe._dict(path="about", title="Login")
		self.assertEqual(site_locale.translate_login_title(other).title, "Login")
