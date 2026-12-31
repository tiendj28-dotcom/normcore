"""NORM-117, phiếu cập nhật v1 đợt 3 và 4: phần chạy trên site (phụ cấp ở tests/test_feat040_allowance.py)."""

import re

import frappe
from frappe.tests.utils import FrappeTestCase

from normcore.api import costing as costing_api
from normcore.api import nc_form, nc_portal
from normcore.api.test_procedure_workflow import WorkflowBase
from normcore.core import numbering
from normcore.procedure import ai_draft
from normcore.tests import costing_fixtures as cf


class TestDuyet(WorkflowBase):
	def test_YC25_cau_bao_mo_dau_bang_ten_va_ma_quy_trinh(self):
		self.proc.db_set(dict(ai_draft.SKELETON_SECTIONS), update_modified=False)
		with self.assertRaises(frappe.ValidationError) as cm:
			self.act(self.clin, "Gửi duyệt")
		service = frappe.db.get_value("NC Technical Service", self.proc.technical_service, "service_name")
		self.assertTrue(str(cm.exception).startswith(f"{service} ({self.name}):"), str(cm.exception))

	def test_YC40_moi_ban_ghi_dem_mot_lan(self):
		frappe.set_user(self.head)
		before = nc_portal.get_inbox()["count"]
		self.act(self.clin, "Gửi duyệt")
		frappe.set_user(self.head)
		box = nc_portal.get_inbox()
		self.assertIn(self.name, [p["name"] for p in box["pending"]])
		self.assertTrue(
			frappe.db.exists(
				"Notification Log", {"for_user": self.head, "document_name": self.name, "read": 0}
			)
		)
		self.assertEqual(box["count"], before + 1)
		frappe.set_user("Administrator")


class TestBoDem(FrappeTestCase):
	def test_YC30_moi_loai_mot_bo_dem(self):
		"""Số của một loại không nhảy theo loại khác, không lùi, và theo đúng mẫu mã của DocType."""
		for doctype in numbering.DOCTYPES:
			numbering.start_series(doctype)

		def name_of(doctype, **values):
			doc = frappe.new_doc(doctype)
			doc.update(values)
			doc.set_new_name()
			return doc.name

		number = lambda n: int(re.search(r"(\d+)$", n).group(1))  # noqa: E731
		first = name_of("NC Equipment Compliance")
		for doctype in ("NC Adjustment Suggestion", "NC Price Proposal", "NC CPI Index"):
			name_of(doctype)
		study = name_of("NC Time Study", technical_service="DV", department="K1")
		second = name_of("NC Equipment Compliance")
		self.assertRegex(first, r"^HSTT-\d{4}-\d{4,}$")
		self.assertRegex(study, r"^BG-DV-K1-\d{4,}$")
		self.assertEqual(number(second), number(first) + 1)
		numbering.start_series("NC Equipment Compliance")  # chạy lại không lùi số
		self.assertEqual(number(name_of("NC Equipment Compliance")), number(second) + 1)

	def test_YC30_dem_tiep_tu_so_dang_co(self):
		key = numbering.series_key("NC CPI Index")
		frappe.db.delete("Series", {"name": key})
		doc = frappe.get_doc({"doctype": "NC CPI Index", "month": "1999-01-01", "index_value": 100}).insert()
		frappe.db.sql("update `tabNC CPI Index` set name='CPI-90210' where name=%s", doc.name)
		numbering.start_series("NC CPI Index")
		self.assertEqual(
			frappe.get_doc({"doctype": "NC CPI Index", "month": "1999-02-01", "index_value": 100})
			.insert()
			.name,
			"CPI-90211",
		)


class TestGiaiTrinh(FrappeTestCase):
	def test_YC24_form_tham_so_khong_con_o_khong_khop(self):
		form = nc_form.get_form("NC Costing Parameter Set")
		self.assertNotIn("is_locked", [f["fieldname"] for s in form["sections"] for f in s["fields"]])

	def test_YC32_dong_nhan_cong_co_so_nguoi_va_don_vi(self):
		params, dept, _sets = cf.make_golden_world()
		cf.make_golden_allocation(dept)
		run = cf.make_golden_run(params)
		run.run_costing()
		name = frappe.db.get_value(
			"NC Service Cost", {"costing_run": run.name, "technical_service": "DV-TEST-A"}
		)
		data = costing_api.get_explanation(name)
		rows = [x for s in data["direct_steps"] for x in s["lines"]]
		norm = {x.line_id: x for x in frappe.get_doc("NC Norm Set", self._norm(name)).lines}
		labor = [x for x in rows if x["component"] == "LABOR" and x["amount"]]
		self.assertTrue(labor)
		for x in labor:
			self.assertEqual(x["headcount"], norm[x["norm_line_id"]].headcount)
			self.assertEqual((x["qty_unit"], x["rate_unit"]), ("phút", "đ/giờ"))
			self.assertAlmostEqual(
				x["headcount"] * x["applied_qty"] / 60 * x["unit_rate"], x["amount"], delta=0.01
			)
		self.assertFalse([x for x in rows if x["component"] in ("DRUG", "SUPPLY") and "qty_unit" in x])
		rule = data["allocation_lines"][0]
		self.assertTrue(rule["rule_name"] and rule["rule_name"] != rule["allocation_rule"])

	def _norm(self, cost):
		return frappe.db.get_value("NC Service Cost", cost, "norm_set")
