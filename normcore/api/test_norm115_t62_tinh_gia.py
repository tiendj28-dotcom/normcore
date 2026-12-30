"""NORM-115 T62: phần API thêm cho màn tính giá, đối soát, giá ở /nc. Gồm vai không quyền và NC Auditor."""

from unittest.mock import patch

import frappe
from frappe.tests.utils import FrappeTestCase

from normcore.api import accounting, export
from normcore.api import costing as costing_api
from normcore.api import price_proposal as pp
from normcore.core import permissions
from normcore.tests import costing_fixtures as cf
from normcore.tests import proposal_fixtures as pf
from normcore.tests.utils import make_user

FIN = "fin.t62g@normcore.test"
AUD = "aud.t62g@normcore.test"
CLIN = "clin.t62g@normcore.test"
HEAD = "head.t62g@normcore.test"
IS_ENQUEUED = "frappe.utils.background_jobs.is_job_enqueued"


class T62Case(FrappeTestCase):
	def setUp(self):
		frappe.set_user("Administrator")
		self.addCleanup(frappe.db.rollback)
		self.addCleanup(frappe.set_user, "Administrator")
		for user, role in (
			(FIN, "NC Finance"),
			(AUD, "NC Auditor"),
			(CLIN, "NC Clinician"),
			(HEAD, "NC Department Head"),
		):
			make_user(user, role)

	def as_user(self, user, fn, *args, **kwargs):
		frappe.set_user(user)
		try:
			return fn(*args, **kwargs)
		finally:
			frappe.set_user("Administrator")


class TestBundleStatus(T62Case):
	def setUp(self):
		super().setUp()
		self.run, _params, self.dept = pf.make_locked_golden_run(FIN)
		self.addCleanup(frappe.cache().delete_value, export._bundle_error_key(self.run.name))

	def _status(self, user=FIN):
		return self.as_user(user, export.get_bundle_status, self.run.name)

	def test_chua_co_ho_so(self):
		with patch(IS_ENQUEUED, return_value=False):
			self.assertEqual(self._status(), {"running": False, "error": "", "bundle": None})

	def test_dang_chay(self):
		with patch(IS_ENQUEUED, return_value=True):
			self.assertTrue(self._status()["running"])

	def test_loi_dong_goi_duoc_bao_va_xoa_khi_chay_lai(self):
		with patch.object(export, "_bundle_files", side_effect=ValueError("hết chỗ")):
			export.build_bundle(self.run.name, FIN)
		frappe.set_user("Administrator")
		with patch(IS_ENQUEUED, return_value=False):
			self.assertEqual(self._status()["error"], "hết chỗ")
			with patch("frappe.enqueue"):
				self.as_user(FIN, export.export_bundle, self.run.name)
			self.assertEqual(self._status()["error"], "")

	def test_quyen(self):
		with patch(IS_ENQUEUED, return_value=False):
			self.assertFalse(self._status(AUD)["running"])  # NC Auditor chỉ đọc
			with self.assertRaises(frappe.PermissionError):
				self._status(CLIN)


class TestAccountingMatrix(T62Case):
	def setUp(self):
		super().setUp()
		_params, dept, _sets = cf.make_golden_world()
		self.imp = cf.make_golden_allocation(dept)

	def _summary(self, user):
		return self.as_user(user, accounting.get_import_summary, self.imp)

	def test_bang_cheo_khop_tong(self):
		s = self._summary(FIN)
		m = s["matrix"]
		self.assertEqual(m["categories"], ["LABOR", "DRUG_SUPPLY", "DEPRECIATION", "UTILITY", "MANAGEMENT"])
		cells = {(r["cost_center"], c): v for r in m["rows"] for c, v in r["amounts"].items()}
		self.assertEqual(cells, {(t["cost_center"], t["cost_category"]): t["amount"] for t in s["totals"]})
		self.assertTrue(cells)
		for r in m["rows"]:
			self.assertAlmostEqual(r["total"], sum(r["amounts"].values()), 2)
			self.assertTrue(r["cost_center_name"])
		self.assertAlmostEqual(m["grand"]["total"], sum(cells.values()), 2)
		self.assertAlmostEqual(sum(m["grand"]["amounts"].values()), m["grand"]["total"], 2)

	def test_quyen(self):
		self.assertTrue(self._summary(AUD)["matrix"]["rows"])
		with self.assertRaises(frappe.PermissionError):
			self._summary(CLIN)


class TestTrialDeltas(T62Case):
	def test_chenh_tung_dong(self):
		origin = {
			"by_component": {"LABOR": 100, "DRUG": 0},
			"alloc_total": 50,
			"full_cost": 150,
			"calculated_price": 160,
			"rounded_price": 200,
		}
		trial = {**origin, "by_component": {"LABOR": 125.5, "DRUG": 10}, "full_cost": 185.5}
		d = costing_api._trial_deltas(origin, trial)
		self.assertEqual(d["LABOR"], {"diff": 25.5, "pct": 25.5})
		self.assertEqual(d["DRUG"], {"diff": 10.0, "pct": None})  # gốc bằng 0 thì không có tỷ lệ
		self.assertEqual(d["alloc_total"], {"diff": 0.0, "pct": 0.0})
		self.assertEqual(d["full_cost"], {"diff": 35.5, "pct": 23.67})


class TestProposalHistory(T62Case):
	def test_ly_do_tra_lai(self):
		run, _params, dept = pf.make_locked_golden_run(FIN)
		permissions.assign_department(HEAD, dept)
		name = self.as_user(FIN, pp.create_proposal, run.name, None, "2026-12-31")["name"]
		self.assertEqual(self.as_user(FIN, pp.get_proposal, name)["history"], [])
		self.as_user(FIN, pp.apply_action, name, "Gửi duyệt")
		self.as_user(HEAD, pp.apply_action, name, "Từ chối", reason="Giá chưa sát thực tế")
		for user in (FIN, AUD):
			h = self.as_user(user, pp.get_proposal, name)["history"]
			self.assertEqual(len(h), 2)
			rejected = next(x for x in h if x["text"].startswith("Từ chối"))
			self.assertIn("Giá chưa sát thực tế", rejected["text"])
		with self.assertRaises(frappe.PermissionError):
			self.as_user(CLIN, pp.get_proposal, name)
