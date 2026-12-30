"""NORM-115 T62: dữ liệu thêm cho màn định mức và phiếu bấm giờ của /nc."""

import frappe
from frappe.tests.utils import FrappeTestCase

from normcore.api import norm, norm_notes, time_study
from normcore.nc_costing.doctype.nc_norm_set.nc_norm_set import make_norm_set
from normcore.nc_costing.doctype.nc_time_study.test_nc_time_study import make_four_step_procedure
from normcore.tests.utils import confirm_norm_set, make_base, make_user


class TestT62DinhMuc(FrappeTestCase):
	def setUp(self):
		frappe.set_user("Administrator")
		self.service, self.dept, _job = make_base("DV-T62", "K62")
		self.proc = make_four_step_procedure(self.service, self.dept, equipment="EQ62")
		self.ns = frappe.get_doc("NC Norm Set", make_norm_set(self.proc.name))

	def tearDown(self):
		frappe.set_user("Administrator")
		frappe.db.rollback()

	def test_ly_do_tra_lai_doc_duoc_tren_nc(self):
		confirm_norm_set(self.ns)
		fin = make_user("fin.t62@normcore.test", "NC Finance")
		frappe.set_user(fin)
		norm.return_set(self.ns.name, "Thiếu hao hụt bước 2")
		r = norm_notes.get_notes(self.ns.name)
		self.assertEqual(r["notes"][0]["text"], "Trả lại về Nháp: Thiếu hao hụt bước 2")
		self.assertEqual(r["notes"][0]["by"], frappe.utils.get_fullname(fin))
		self.assertIn(fin, r["names"])
		self.assertIsNone(r["qc_plan"])

	def test_auditor_doc_duoc_vai_tro_khong_quyen_bi_tu_choi(self):
		frappe.set_user(make_user("aud.t62@normcore.test", "NC Auditor"))
		self.assertEqual(norm_notes.get_notes(self.ns.name)["notes"], [])
		frappe.set_user("Guest")
		self.assertRaises(frappe.PermissionError, norm_notes.get_notes, self.ns.name)

	def test_phieu_bam_gio_co_thiet_bi_cua_buoc_va_ten_nguoi_bam(self):
		doc = frappe.get_doc(
			{
				"doctype": "NC Time Study",
				"technical_service": self.service,
				"department": self.dept,
				"observer": "Administrator",
			}
		).insert()
		r = time_study.get_entry(doc.name)
		self.assertEqual([x["value"] for x in r["steps"][0]["equipment_options"]], ["EQ62"])
		self.assertEqual(r["steps"][1]["equipment_options"], [])
		self.assertEqual(r["observer_name"], frappe.utils.get_fullname("Administrator"))
