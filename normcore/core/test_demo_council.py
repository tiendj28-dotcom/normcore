"""NORM-110: đặt Thư ký Hội đồng demo bằng patch idempotent (không tạo user)."""

import frappe
from frappe.tests.utils import FrappeTestCase

from normcore.core import demo_council

TEST_USER = "thuky.test.norm110@example.com"
ROLE = "NC Council Member"


def _make_user(email, enabled=1, roles=(ROLE,)):
	if frappe.db.exists("User", email):
		return frappe.get_doc("User", email)
	u = frappe.get_doc(
		{
			"doctype": "User",
			"email": email,
			"first_name": "Thu ky",
			"enabled": enabled,
			"send_welcome_email": 0,
		}
	)
	u.insert(ignore_permissions=True)
	if roles:
		u.add_roles(*roles)
	return u


class TestDemoCouncil(FrappeTestCase):
	def setUp(self):
		frappe.set_user("Administrator")
		self.old = frappe.db.get_single_value("NC Settings", "council_secretary")

	def tearDown(self):
		frappe.db.rollback()
		frappe.db.set_single_value("NC Settings", "council_secretary", self.old)

	def _sec(self):
		return frappe.db.get_single_value("NC Settings", "council_secretary")

	def _set_admin(self):
		frappe.db.set_single_value("NC Settings", "council_secretary", "Administrator")

	def test_NORM110_khong_co_user_khong_doi(self):
		self._set_admin()
		r = demo_council.ensure_demo_council_secretary("khong.co.norm110@example.com")
		assert r["status"] == "no_user"
		assert self._sec() == "Administrator"

	def test_NORM110_dat_thu_ky_khi_la_administrator(self):
		_make_user(TEST_USER)
		self._set_admin()
		r = demo_council.ensure_demo_council_secretary(TEST_USER)
		assert r["status"] == "set"
		assert self._sec() == TEST_USER

	def test_NORM110_dat_thu_ky_khi_rong(self):
		_make_user(TEST_USER)
		frappe.db.set_single_value("NC Settings", "council_secretary", None)
		r = demo_council.ensure_demo_council_secretary(TEST_USER)
		assert r["status"] == "set"
		assert self._sec() == TEST_USER

	def test_NORM110_chay_lai_khong_doi(self):
		_make_user(TEST_USER)
		self._set_admin()
		demo_council.ensure_demo_council_secretary(TEST_USER)
		r = demo_council.ensure_demo_council_secretary(TEST_USER)
		assert r["status"] == "already_set"
		assert self._sec() == TEST_USER

	def test_NORM110_them_vai_tro_khi_thieu(self):
		_make_user(TEST_USER, roles=())
		self._set_admin()
		r = demo_council.ensure_demo_council_secretary(TEST_USER)
		assert r["status"] == "set"
		assert ROLE in frappe.get_roles(TEST_USER)
		assert self._sec() == TEST_USER

	def test_NORM110_giu_thu_ky_that(self):
		_make_user(TEST_USER)
		other = _make_user("thuky.khac.norm110@example.com")
		frappe.db.set_single_value("NC Settings", "council_secretary", other.name)
		r = demo_council.ensure_demo_council_secretary(TEST_USER)
		assert r["status"] == "kept_existing"
		assert self._sec() == other.name

	def test_NORM110_user_bi_khoa(self):
		_make_user(TEST_USER, enabled=0)
		self._set_admin()
		r = demo_council.ensure_demo_council_secretary(TEST_USER)
		assert r["status"] == "user_disabled"
		assert self._sec() == "Administrator"

	def test_NORM110_patch_execute_goi_ham(self):
		from normcore.patches import set_demo_council_secretary

		_make_user(demo_council.DEMO_SECRETARY)
		self._set_admin()
		set_demo_council_secretary.execute()
		assert self._sec() == demo_council.DEMO_SECRETARY
