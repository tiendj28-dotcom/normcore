"""NORM-115: luồng duyệt (G1, G35; sẽ mở rộng ở T04, T05)."""

import frappe
from frappe.tests.utils import FrappeTestCase

from normcore.api import procedure_workflow as wf
from normcore.tests.utils import make_base, make_procedure, make_user, to_state


class TestNorm115SubmitCheck(FrappeTestCase):
	def setUp(self):
		frappe.set_user("Administrator")
		service, department, _job = make_base()
		self.proc = make_procedure(service, department)

	def tearDown(self):
		frappe.set_user("Administrator")
		frappe.db.rollback()

	def test_get_submit_check_tra_loi_canh_bao_va_nhan_dien(self):
		out = wf.get_submit_check(self.proc.name)
		self.assertEqual(out["errors"], [])
		self.assertEqual(out["identity"]["service"], "DV-TEST-A")
		self.assertEqual(out["identity"]["department_name"], "Khoa thử")
		keys = [e["key"] for e in out["warnings"]["empty_sections"]]
		self.assertIn("overview", keys)  # quy trình mới chưa có nội dung

	def test_get_submit_check_khong_co_quyen_doc(self):
		user = make_user("n115.noperm@example.com")
		frappe.set_user(user)
		with self.assertRaises(frappe.PermissionError):
			wf.get_submit_check(self.proc.name)

	def test_G1_G35_dong_y_bi_chan_khi_con_loi(self):
		to_state(self.proc, "Chờ trưởng khoa duyệt")
		frappe.db.delete("NC Procedure Step", {"parent": self.proc.name})
		with self.assertRaises(frappe.ValidationError):
			wf.apply_action(self.proc.name, "Đồng ý")
		self.assertEqual(
			frappe.db.get_value("NC Clinical Procedure", self.proc.name, "workflow_state"),
			"Chờ trưởng khoa duyệt",
		)

	def test_dong_y_van_chay_khi_het_loi(self):
		to_state(self.proc, "Chờ trưởng khoa duyệt")
		wf.apply_action(self.proc.name, "Đồng ý")
		self.assertEqual(
			frappe.db.get_value("NC Clinical Procedure", self.proc.name, "workflow_state"),
			"Chờ hội đồng thẩm định",
		)
