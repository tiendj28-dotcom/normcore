"""NORM-115 T08 (L6): cơ cấu giá thành đủ 100% và nhãn tiếng Việt ở bảng giải trình."""

import frappe
from frappe.tests.utils import FrappeTestCase

from normcore.api import costing as costing_api
from normcore.tests import proposal_fixtures as pf
from normcore.tests.utils import make_user

FIN = pf.FIN_USER


class TestNorm115Explanation(FrappeTestCase):
	def setUp(self):
		frappe.set_user("Administrator")
		make_user(FIN, "NC Finance")
		self.run, self.params, self.dept = pf.make_locked_golden_run(FIN)

	def tearDown(self):
		frappe.set_user("Administrator")
		frappe.db.rollback()

	def test_L6_structure_cong_du_100_va_nhan_tieng_viet(self):
		frappe.set_user(FIN)
		sc = frappe.get_value(
			"NC Service Cost", {"costing_run": self.run.name, "technical_service": "DV-TEST-A"}
		)
		e = costing_api.get_explanation(sc)
		self.assertEqual(round(sum(x["share_pct"] for x in e["structure"]), 1), 100.0)
		self.assertEqual(
			round(sum(x["amount"] for x in e["structure"]), 2), round(float(e["header"]["full_cost"]), 2)
		)
		for x in e["structure"]:
			self.assertNotIn(x["label"], ("LABOR", "DRUG_SUPPLY", "ALLOCATION"))
		for ln in e["allocation_lines"]:
			self.assertNotEqual(ln["component_label"], "")
