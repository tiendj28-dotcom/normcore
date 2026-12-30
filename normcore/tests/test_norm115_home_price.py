"""NORM-115 T08 (L4, L5, G20, T11): lý do dưới giá thành, cờ giá, nhân bản lần tính, cảnh báo."""

import frappe
from frappe.tests.utils import FrappeTestCase

from normcore.api import costing as costing_api
from normcore.api import home
from normcore.api import price_proposal as pp_api
from normcore.tests import costing_fixtures as cf
from normcore.tests import proposal_fixtures as pf
from normcore.tests.utils import make_user

FIN = pf.FIN_USER


class TestNorm115Price(FrappeTestCase):
	def setUp(self):
		frappe.set_user("Administrator")
		make_user(FIN, "NC Finance")
		self.run, self.params, self.dept = pf.make_locked_golden_run(FIN)

	def tearDown(self):
		frappe.set_user("Administrator")
		frappe.db.rollback()

	def _proposal(self, state):
		frappe.set_user(FIN)
		name = pp_api.create_proposal(self.run.name)["name"]
		frappe.set_user("Administrator")
		frappe.db.set_value("NC Price Proposal", name, "workflow_state", state)
		return name

	def _price_flag(self, service="DV-TEST-A"):
		return next(f[4] for f in home._service_flags() if f[0] == service)

	def test_L5_chua_co_phuong_an_duyet_thi_co_gia_sai(self):
		self.assertFalse(self._price_flag())
		self._proposal("Nháp")
		self.assertFalse(self._price_flag())

	def test_L5_phuong_an_da_duyet_dat_co_gia(self):
		self._proposal("Đã duyệt")
		self.assertTrue(self._price_flag())
		self.assertTrue(self._price_flag("DV-TEST-B"))

	def test_L4_get_proposal_co_ly_do_va_chenh_lech(self):
		name = self._proposal("Nháp")
		frappe.set_user(FIN)
		out = pp_api.get_proposal(name)
		for item in out["items"]:
			self.assertIn("below_cost_reason", item)
			self.assertIn("diff_vs_cost_pct", item)
			self.assertIsNone(item["below_cost_reason"])  # lần tính vàng không dưới giá thành

	def test_G20_nhan_ban_voi_ten_moi_va_thong_tin_lan_tinh(self):
		frappe.set_user(FIN)
		new = costing_api.duplicate_run(self.run.name, "Lần tính quý 1")["name"]
		self.assertEqual(frappe.db.get_value("NC Costing Run", new, "title"), "Lần tính quý 1")
		default = costing_api.duplicate_run(self.run.name)["name"]
		self.assertIn("(bản sao)", frappe.db.get_value("NC Costing Run", default, "title"))
		res = costing_api.get_run_results(self.run.name)
		self.assertEqual(res["run"]["name"], self.run.name)
		self.assertTrue(res["run"]["creation"])
		self.assertTrue(res["run"]["owner_name"])
		for r in res["results"]:
			self.assertIsInstance(r["warnings"], list)
