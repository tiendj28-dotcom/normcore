"""NORM-94 YC-03 (TD 2.3 bước 3): bộ định mức "Đã khóa" và lần tính giá "Đã khóa" không sửa được
qua frappe.client.save, set_value và lưu độc lập dòng con (DI-06, FR-NORM-012, FR-COST-012). So CSDL."""

import json

import frappe
from frappe.client import save, set_value
from frappe.tests.utils import FrappeTestCase

from normcore.api import test_norm_version as nv
from normcore.tests import proposal_fixtures as pf
from normcore.tests.utils import make_user

DENIED = (frappe.ValidationError, frappe.PermissionError)


class _Denied:
	def denied(self, user, fn, *a, **kw):
		frappe.db.savepoint("n94_lk")
		frappe.set_user(user)
		try:
			with self.assertRaises(DENIED):
				fn(*a, **kw)
		finally:
			frappe.set_user("Administrator")
			frappe.db.rollback(save_point="n94_lk")


class TestNormSetLocked(_Denied, FrappeTestCase):
	def setUp(self):
		frappe.set_user("Administrator")
		self.fin = make_user("fin.n94lk@normcore.test", "NC Finance")
		self.base = nv.TestNormVersion("test_TC_NORM_08_phien_ban_theo_quy_trinh_moi")
		self.base.setUp()  # dựng bộ định mức đã khóa theo FEAT-013

	def tearDown(self):
		frappe.set_user("Administrator")
		frappe.db.rollback()

	def test_YC03_bo_dinh_muc_lan_tinh_da_khoa_bo_dinh_muc(self):
		name = self.base.src
		ns = frappe.get_doc("NC Norm Set", name)
		self.assertEqual(ns.status, "Đã khóa")
		line = ns.lines[0]
		before = frappe.db.get_value("NC Norm Line", line.name, "hospital_qty")
		d = ns.as_dict()
		d["lines"][0]["hospital_qty"] = float(before or 0) + 5
		self.denied(self.fin, save, json.dumps(d, default=str))
		self.assertEqual(frappe.db.get_value("NC Norm Line", line.name, "hospital_qty"), before)
		tpt = frappe.db.get_value("NC Norm Set", name, "tests_per_tube")
		self.denied(self.fin, set_value, "NC Norm Set", name, "tests_per_tube", 7)
		self.assertEqual(frappe.db.get_value("NC Norm Set", name, "tests_per_tube"), tpt)
		self.denied(self.fin, set_value, "NC Norm Line", line.name, "hospital_qty", 99)
		self.assertEqual(frappe.db.get_value("NC Norm Line", line.name, "hospital_qty"), before)

		def save_line():
			row = frappe.get_doc("NC Norm Line", line.name)
			row.hospital_qty = float(before or 0) + 7
			row.save()

		self.denied(self.fin, save_line)
		self.assertEqual(frappe.db.get_value("NC Norm Line", line.name, "hospital_qty"), before)
		# quyền hệ thống (Administrator): chỉ khóa nội dung mới chặn được, không nhờ thiếu quyền ghi
		self.denied("Administrator", save_line)
		self.assertEqual(frappe.db.get_value("NC Norm Line", line.name, "hospital_qty"), before)


class TestCostingRunLocked(_Denied, FrappeTestCase):
	def setUp(self):
		frappe.set_user("Administrator")
		self.fin = make_user(pf.FIN_USER, "NC Finance")
		self.run, self.params, self.dept = pf.make_locked_golden_run(self.fin)

	def tearDown(self):
		frappe.set_user("Administrator")
		frappe.db.rollback()

	def test_YC03_bo_dinh_muc_lan_tinh_da_khoa_lan_tinh(self):
		run = frappe.get_doc("NC Costing Run", self.run.name)
		self.assertEqual(run.status, "Đã khóa")
		before = frappe.db.get_value("NC Costing Run", run.name, "title")
		d = run.as_dict()
		d["title"] = "Sửa trái phép"
		self.denied(self.fin, save, json.dumps(d, default=str))
		self.denied(self.fin, set_value, "NC Costing Run", run.name, "title", "Sửa trái phép")
		self.assertEqual(frappe.db.get_value("NC Costing Run", run.name, "title"), before)
		cost = frappe.get_all("NC Service Cost", {"costing_run": run.name}, pluck="name")[0]
		self.assertTrue(cost)

		def edit_cost():
			doc = frappe.get_doc("NC Service Cost", cost)
			doc.full_cost = 1
			doc.save()

		before_cost = frappe.db.get_value("NC Service Cost", cost, "full_cost")
		self.denied(self.fin, edit_cost)
		self.assertEqual(frappe.db.get_value("NC Service Cost", cost, "full_cost"), before_cost)
