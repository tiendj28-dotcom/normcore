"""AMD-SVC2538-01: danh mục kỹ thuật QĐ 2538 và dịch vụ kỹ thuật lấy từ danh mục (FR-SVC-001, 012..014)."""

import io

import frappe
from frappe.tests.utils import FrappeTestCase
from openpyxl import Workbook

from normcore.api import importer as api
from normcore.api import technique_catalog
from normcore.procedure import technique_catalog as tc
from normcore.tests.utils import make_user

NAME_1_1 = "Phẫu thuật xử lý vết thương da đầu phức tạp"


def _xlsx(rows):
	wb = Workbook()
	for r in rows:
		wb.active.append(r)
	buf = io.BytesIO()
	wb.save(buf)
	return buf.getvalue()


class TestTechniqueCatalog(FrappeTestCase):
	@classmethod
	def setUpClass(cls):
		super().setUpClass()
		technique_catalog.ensure_specialties()
		technique_catalog.ensure_catalog()
		frappe.db.commit()  # dữ liệu nền, như sau migrate

	def setUp(self):
		frappe.set_user("Administrator")

	def tearDown(self):
		frappe.set_user("Administrator")
		frappe.db.rollback()

	def test_TC_SVC_05_du_danh_muc_va_30_chuong(self):
		self.assertEqual(frappe.db.count("NC Technique Catalog"), tc.EXPECTED_ROWS)
		for no, name in tc.CHAPTERS:
			self.assertTrue(frappe.db.exists("NC Specialty", str(no)), name)
		self.assertEqual(technique_catalog.ensure_catalog(), 0)  # chạy lại không nạp trùng

	def test_TC_SVC_05_chi_doc_voi_moi_vai_tro(self):
		roles = ("NC Document Controller", "NC Admin", "NC Auditor")
		users = [make_user(f"cat.ro{i}@normcore.test", role) for i, role in enumerate(roles)]
		for user in users:
			frappe.set_user(user)
			self.assertTrue(frappe.has_permission("NC Technique Catalog", "read"))
			self.assertFalse(frappe.has_permission("NC Technique Catalog", "write"))
			self.assertFalse(frappe.has_permission("NC Technique Catalog", "create"))
			self.assertFalse(frappe.has_permission("NC Technique Catalog", "delete"))

	def test_TC_SVC_06_chon_ma_1_1_tu_dien(self):
		doc = frappe.get_doc(
			{"doctype": "NC Technical Service", "specialty": "2", "catalog_code": "1.1"}
		).insert()
		self.assertEqual(doc.name, "1.1")
		self.assertEqual(
			(
				doc.service_code,
				doc.service_name,
				doc.specialty,
				doc.moh_stt,
				doc.legacy_codes,
				doc.pttt_class,
			),
			("1.1", NAME_1_1, "1", 1, "10.1", "P1"),
		)
		self.assertEqual(doc.out_of_catalog, 0)

	def test_TC_SVC_06_khong_sua_ten_lay_tu_danh_muc(self):
		doc = frappe.get_doc({"doctype": "NC Technical Service", "catalog_code": "1.10"}).insert()
		doc.service_name = "Tên tự gõ"
		doc.save()
		self.assertNotEqual(doc.service_name, "Tên tự gõ")
		self.assertEqual(doc.moh_stt, 10)

	def test_TC_SVC_06_khong_doi_ma_danh_muc_sau_khi_luu(self):
		doc = frappe.get_doc({"doctype": "NC Technical Service", "catalog_code": "1.2"}).insert()
		doc.catalog_code = "1.3"
		self.assertRaises(frappe.ValidationError, doc.save)

	def test_TBD_19_dich_vu_ngoai_danh_muc(self):
		doc = frappe.get_doc(
			{"doctype": "NC Technical Service", "service_code": "KB-01", "service_name": "Khám bệnh"}
		).insert()
		self.assertEqual((doc.out_of_catalog, doc.catalog_code, doc.service_name), (1, None, "Khám bệnh"))

	def test_TBD_19_ma_dang_chuong_stt_khong_co_trong_danh_muc(self):
		doc = frappe.get_doc(
			{
				"doctype": "NC Technical Service",
				"service_code": "99.1",
				"service_name": "X",
				"out_of_catalog": 1,
			}
		)
		with self.assertRaises(frappe.ValidationError) as ctx:
			doc.insert()
		self.assertIn("99.1", str(ctx.exception))

	def test_TC_SVC_07_nhap_ma_danh_muc_lay_ten_tu_danh_muc(self):
		frappe.set_user(make_user("dc.cat@normcore.test", "NC Document Controller"))
		head = ["Mã dịch vụ *", "Tên dịch vụ *", "Chuyên khoa"]
		res = api.run_import(
			"nc_technical_service", _xlsx([head, ["1.1", "Tên gõ sai", None], ["KB-02", "Khám", None]]), "ghi"
		)
		self.assertEqual((res["created"], res["error_count"]), (2, 0))
		got = frappe.db.get_value("NC Technical Service", "1.1", ["service_name", "specialty", "pttt_class"])
		self.assertEqual(got, (NAME_1_1, "1", "P1"))
		self.assertEqual(frappe.db.get_value("NC Technical Service", "KB-02", "out_of_catalog"), 1)
		again = api.run_import("nc_technical_service", _xlsx([head, ["1.1", "Tên gõ sai", None]]), "ghi")
		self.assertEqual((again["unchanged"], again["updated"]), (1, 0))
