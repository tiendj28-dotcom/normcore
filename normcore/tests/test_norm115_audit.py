"""NORM-115 T06 (TD 4.2; L2, G3, G10): sổ sự kiện."""

import frappe
from frappe.tests.utils import FrappeTestCase

from normcore.api import audit as audit_api
from normcore.api import procedure as proc_api
from normcore.api import procedure_workflow as wf
from normcore.tests.utils import make_base, make_procedure, to_state


class TestNorm115Audit(FrappeTestCase):
	def setUp(self):
		frappe.set_user("Administrator")
		service, department, _job = make_base()
		self.proc = make_procedure(service, department)

	def tearDown(self):
		frappe.set_user("Administrator")
		frappe.db.rollback()

	def _edits(self):
		return audit_api.get_events("NC Clinical Procedure", self.proc.name, limit=1000)

	def _edit_events(self):
		return [e for e in self._edits() if e["event_type"] == "Sửa nội dung"]

	def test_G3_them_buoc_sinh_dung_mot_su_kien(self):
		before = len(self._edit_events())
		proc_api.add_step(self.proc.name, "Thực hiện", "Bước mới", "Mô tả")
		events = self._edit_events()
		self.assertEqual(len(events), before + 1)
		self.assertTrue(events[-1]["detail"].startswith("Thêm bước S002 — Bước mới"))

	def test_G3_luu_phan_chi_ghi_khi_co_thay_doi(self):
		proc_api.save_sections(self.proc.name, {"overview": "Nội dung"})
		self.assertEqual(self._edit_events()[-1]["detail"], "Lưu phần: Đại cương")
		n = len(self._edit_events())
		proc_api.save_sections(self.proc.name, {"overview": "Nội dung"})
		self.assertEqual(len(self._edit_events()), n)

	def test_L2_desc_va_count(self):
		proc_api.add_step(self.proc.name, "Thực hiện", "A", "a")
		proc_api.add_step(self.proc.name, "Thực hiện", "B", "b")
		latest = audit_api.get_events("NC Clinical Procedure", self.proc.name, limit=1, order="desc")
		self.assertEqual(len(latest), 1)
		self.assertIn("Thêm bước S003", latest[0]["detail"])
		total = audit_api.count_events("NC Clinical Procedure", self.proc.name)
		self.assertEqual(total, len(self._edits()))
		page2 = audit_api.get_events("NC Clinical Procedure", self.proc.name, limit=1, order="desc", start=1)
		self.assertIn("Thêm bước S002", page2[0]["detail"])

	def test_order_khong_hop_le(self):
		with self.assertRaises(frappe.ValidationError):
			audit_api.get_events(order="sideways")

	def test_G10_tu_choi_co_nhan_cap_truong_khoa(self):
		to_state(self.proc, "Chờ trưởng khoa duyệt")
		wf.apply_action(self.proc.name, "Từ chối", reason="thiếu căn cứ")
		events = audit_api.get_events("NC Clinical Procedure", self.proc.name, limit=1, order="desc")
		self.assertEqual(events[0]["event_label"], "Từ chối (cấp trưởng khoa)")
		self.assertEqual(events[0]["detail"], "thiếu căn cứ")
