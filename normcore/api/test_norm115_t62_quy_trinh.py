"""NORM-115 T62: phần quy trình, văn bản, nhật ký của /nc phải dùng được như bên Desk."""

from unittest.mock import patch

import frappe
from frappe.tests.utils import FrappeTestCase

from normcore.api import audit as audit_api
from normcore.api import procedure as api
from normcore.api.test_procedure_ai import AIDraftBase
from normcore.core import audit
from normcore.tests.utils import make_user

OTHER = "DV-TEST-OTHER"
REF = "T62-NHAT-KY"


class TestTimThemNguon(AIDraftBase):
	def test_T62_tim_them_muc_tra_ten_muc(self):
		"""Tìm theo mã dịch vụ khác ra mục của dịch vụ đó, kèm tên bản ghi để chọn được."""
		rows = api.search_extra_sources(OTHER, self.service)
		self.assertEqual([r["name"] for r in rows], [self.sec["5"]])
		self.assertEqual(rows[0]["section_no"], "5")

	def test_T62_tim_them_muc_bo_muc_da_anh_xa(self):
		"""Mục 1, 2 đã là nguồn của dịch vụ nên không hiện lại ở phần chọn thêm."""
		self.assertEqual(api.search_extra_sources(self.service, self.service), [])

	def test_N13_chi_khop_noi_dung_thi_noi_ro(self):
		"""Tên mục không chứa từ khóa: trả cờ và đoạn trích để màn hình nói rõ vì sao có kết quả."""
		found = {
			"mode": "text",
			"rows": [
				{"section": "S1", "heading": "Đo huyết áp", "snippet": "a"},
				{"section": "S2", "heading": "Siêu âm", "snippet": "…đo huyết áp…"},
			],
		}
		with patch("normcore.api.library.search_sections", return_value=found):
			rows = api.search_extra_sources("huyết áp", self.service)
		self.assertEqual([(r["name"], r["content_only"]) for r in rows], [("S1", 0), ("S2", 1)])
		self.assertEqual(rows[1]["snippet"], "…đo huyết áp…")

	def test_T62_tim_them_muc_can_quyen_tao(self):
		for user in (self.auditor, self.finance):
			frappe.set_user(user)
			with self.assertRaises(frappe.PermissionError):
				api.search_extra_sources(OTHER, self.service)


class TestLocNhatKy(FrappeTestCase):
	def setUp(self):
		frappe.set_user("Administrator")
		self.auditor = make_user("aud.t62@normcore.test", "NC Auditor")
		self.clin = make_user("clin.t62@normcore.test", "NC Clinician")
		audit.log_event("Xóa", "NC Department", REF, before_value='{"name": "T62"}', ignore_links=True)
		audit.log_event("Xuất tệp", "NC Department", REF, detail="t62.xlsx", ignore_links=True)

	def tearDown(self):
		frappe.set_user("Administrator")
		frappe.db.rollback()

	def test_T62_loc_theo_loai_su_kien(self):
		frappe.set_user(self.auditor)
		self.assertEqual(audit_api.count_events(ref_name=REF), 2)
		self.assertEqual(audit_api.count_events(ref_name=REF, event_type="Xóa"), 1)
		rows = audit_api.get_events(ref_name=REF, event_type="Xuất tệp")
		self.assertEqual([r["detail"] for r in rows], ["t62.xlsx"])

	def test_T62_tra_gia_tri_truoc(self):
		frappe.set_user(self.auditor)
		rows = audit_api.get_events(ref_name=REF, event_type="Xóa")
		self.assertEqual(rows[0]["before_value"], '{"name": "T62"}')

	def test_T62_nguoi_soan_khong_xem_duoc_nhat_ky(self):
		frappe.set_user(self.clin)
		for fn in (audit_api.get_events, audit_api.count_events):
			with self.assertRaises(frappe.PermissionError):
				fn(ref_name=REF, event_type="Xóa")
