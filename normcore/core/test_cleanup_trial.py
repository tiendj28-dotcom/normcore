"""NORM-117: công cụ dọn dữ liệu thử (mục 6 phiếu cập nhật v1)."""

from unittest.mock import patch

import frappe
from frappe.tests.utils import FrappeTestCase

from normcore.core import cleanup_trial as ct
from normcore.tests.utils import make_base, make_procedure, to_state


class TestSplit(FrappeTestCase):
	def test_nhan_dung_ma_thu(self):
		for x in ("THU-N51-A", "THU 1", "THU", "Smoke 1", "Smoke-PS"):
			self.assertTrue(ct.TEST.match(x), x)
		for x in ("THUOC-01", "Thuốc tê", "THUỐC TÊ", "Thủ thuật", "THỦ THUẬT", "Smoker", "QT-28.1-K01-v1"):
			self.assertFalse(ct.TEST.match(x), x)
		self.assertTrue(ct.KEEP.match("GV-01") and ct.KEEP.match("AB-NGOAI") and ct.KEEP.match("GV01"))

	def test_xoa_theo_ban_ghi_cha_va_giu_ban_dang_duoc_dung(self):
		sv, item, qt, gv_qt = (
			("NC Technical Service", "THU-A"),
			("NC Item", "THU-VT"),
			("NC Clinical Procedure", "QT-THU-A"),
			("NC Clinical Procedure", "QT-GV"),
		)
		gv = ("NC Technical Service", "GV-1")
		edges = [
			(qt, "technical_service", sv),
			(qt, "", item),
			(gv_qt, "technical_service", gv),
			(gv_qt, "", item),
		]
		doomed, kept = ct.split({sv, item, qt, gv, gv_qt}, edges, {sv, item}, {gv})
		self.assertEqual(doomed, {sv, qt})
		self.assertEqual(kept, {item: gv_qt})

	def test_giu_lan_tinh_thi_giu_ca_ket_qua_cua_no(self):
		run, cost, gv = (
			("NC Costing Run", "TG-1"),
			("NC Service Cost", "SC-1"),
			("NC Technical Service", "GV-1"),
		)
		doomed, kept = ct.split({run, cost, gv}, [(cost, "costing_run", run), (gv, "", run)], {run}, {gv})
		self.assertEqual((doomed, set(kept)), (set(), {run, cost}))

	def test_lan_tinh_chi_gom_dich_vu_thu_thi_xoa(self):
		thu, gv = ("NC Technical Service", "THU-A"), ("NC Technical Service", "GV-1")
		only, both = ("NC Costing Run", "TG-24"), ("NC Costing Run", "TG-33")
		edges = [(only, "", thu)]
		doomed, kept = ct.split({thu, gv, only, both}, edges, {thu}, {gv}, {only: {thu}, both: {thu, gv}})
		self.assertEqual((doomed, kept), ({thu, only}, {}))

	def test_quy_trinh_cua_dich_vu_gv_o_khoa_thu_thi_giu_ca_khoa(self):
		khoa, gv, qt = (
			("NC Department", "THU-K"),
			("NC Technical Service", "GV-1"),
			("NC Clinical Procedure", "Q"),
		)
		edges = [(qt, "technical_service", gv), (qt, "department", khoa)]
		doomed, kept = ct.split({khoa, gv, qt}, edges, {khoa}, {gv})
		self.assertEqual((doomed, kept), (set(), {khoa: qt}))


class TestCleanup(FrappeTestCase):
	def setUp(self):
		self.addCleanup(frappe.db.rollback)
		make_base()
		make_base("THU-DON")
		self.proc = make_procedure("THU-DON", "KHOA-TEST")
		to_state(self.proc, "Đã ban hành")
		self.other = make_procedure("DV-TEST-A", "KHOA-TEST").name
		for p in (
			patch.object(ct, "NAMED", {}),
			patch.object(ct, "TEST_HEAD", ("KHOA-TEST", "x@example.com")),
		):
			p.start()
			self.addCleanup(p.stop)

	def test_xoa_du_lieu_thu_ke_ca_da_ban_hanh_va_ghi_nhat_ky(self):
		p = ct.plan()
		self.assertIn(("NC Technical Service", "THU-DON"), p["delete"])
		self.assertIn(("NC Clinical Procedure", self.proc.name), p["delete"])
		self.assertNotIn(("NC Clinical Procedure", self.other), p["delete"])
		ct._delete(p)
		self.assertFalse(frappe.db.exists("NC Clinical Procedure", self.proc.name))
		self.assertFalse(frappe.db.exists("NC Technical Service", "THU-DON"))
		self.assertTrue(frappe.db.exists("NC Clinical Procedure", self.other))
		self.assertTrue(frappe.db.exists("NC Audit Event", {"ref_name": self.proc.name, "event_type": "Xóa"}))

	def test_khong_dung_ma_hoac_chua_sao_luu_thi_khong_xoa(self):
		with patch.object(ct, "_delete") as delete:
			self.assertRaises(frappe.ValidationError, ct.run)
			self.assertRaises(frappe.ValidationError, ct.run, "sai")
			for age in (None, ct.BACKUP_MAX_AGE + 1):
				with patch.object(ct, "_backup_age", return_value=age):
					self.assertRaises(frappe.ValidationError, ct.run, ct.plan()["code"])
			delete.assert_not_called()

	def test_danh_sach_doi_thi_ma_doi(self):
		before = ct.plan()["code"]
		self.assertEqual(before, ct.plan()["code"])
		make_base("THU-DON-2")
		self.assertNotEqual(before, ct.plan()["code"])

	def test_xoa_trong_phan_loai_don_vi(self):
		s = frappe.get_single("NC Settings")
		s.update({"autonomy_group": "Nhóm 3", "autonomy_doc_no": "THU", "autonomy_doc_date": "2026-01-01"})
		s.update({"facility_class": "II", "autonomy_change_reason": "thử"})
		s.save(ignore_permissions=True)
		p = ct.plan()
		self.assertTrue(p["clear_autonomy"])
		ct._delete({**p, "delete": [], "unmap": [], "user_permissions": []})
		s = frappe.get_single("NC Settings")
		self.assertFalse(s.autonomy_group or s.autonomy_doc_no or s.facility_class)
