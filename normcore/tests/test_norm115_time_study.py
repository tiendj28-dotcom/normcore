"""NORM-115 T07 (TD 4.4; G15): chức danh theo bước trên phiếu bấm giờ."""

import frappe
from frappe.tests.utils import FrappeTestCase

from normcore.api import norm_warnings
from normcore.api import time_study as api
from normcore.nc_costing.doctype.nc_norm_set.nc_norm_set import make_norm_set
from normcore.nc_costing.doctype.nc_time_study.test_nc_time_study import make_four_step_procedure
from normcore.tests.utils import make_base


class TestNorm115TimeStudy(FrappeTestCase):
	def setUp(self):
		frappe.set_user("Administrator")
		self.service, self.dept, _job = make_base("DV-N115", "K01")
		self.proc = make_four_step_procedure(self.service, self.dept)
		self.doc = frappe.get_doc(
			{"doctype": "NC Time Study", "technical_service": self.service, "department": self.dept}
		).insert()

	def tearDown(self):
		frappe.set_user("Administrator")
		frappe.db.rollback()

	def test_G15_job_title_options_theo_buoc(self):
		r = api.get_entry(self.doc.name)
		by_step = {s["step_id"]: [o["value"] for o in s["job_title_options"]] for s in r["steps"]}
		s1, s2, s3 = (self.proc.steps[i].step_id for i in range(3))
		self.assertEqual(by_step[s1], ["BS"])
		self.assertEqual(sorted(by_step[s2]), ["BS", "DD"])
		self.assertEqual(by_step[s3], [])
		self.assertIn("BS", [t["value"] for t in r["all_job_titles"]])

	def test_G34_get_lock_warnings(self):
		ns = make_norm_set(self.proc.name)
		out = norm_warnings.get_lock_warnings(ns.name if hasattr(ns, "name") else ns)
		self.assertIn("lines_missing_price", out)
		self.assertIn("steps_without_resources", out)
		for line in out["lines_missing_price"]:
			self.assertTrue(line["line_id"])
