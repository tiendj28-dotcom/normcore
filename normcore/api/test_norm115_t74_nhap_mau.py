"""NORM-115 T74 (T4, G46): tệp mẫu của từng bộ nhập tải về, không sửa gì, nạp thử rồi ghi được."""

import frappe
from frappe.tests.utils import FrappeTestCase

from normcore.api import importer as api
from normcore.core.importer import REGISTRY
from normcore.nc_library.doctype.nc_legal_document.library_fixtures import make_legal_file
from normcore.tests.utils import (
	ensure,
	ensure_service,
	make_base,
	make_cls_data,
	make_qc_items,
)


class TestTemplateRoundTrip(FrappeTestCase):
	def setUp(self):
		frappe.set_user("Administrator")

	def tearDown(self):
		frappe.set_user("Administrator")
		frappe.db.rollback()

	def _world(self):
		"""Danh mục mà dòng ví dụ của các tệp mẫu trỏ tới."""
		make_base("DV-TEST-A", "K01")
		make_cls_data("HS", ensure_service("GLU"))
		for code in ("VD-K01", "XN"):
			make_base(department=code)
		make_qc_items()
		ensure(
			"NC Benchmark Facility",
			"facility_name",
			"Bệnh viện mẫu",
			province="Hà Nội",
			ownership="Công lập",
			facility_level="Hạng I",
		)
		ensure(
			"NC Price Category",
			"category_code",
			"VD-LG01",
			category_name="Loại giá mẫu",
			approval_authority="Bệnh viện",
		)
		url = make_legal_file("kd-tb01.pdf")  # Frappe thêm hậu tố khi đĩa còn tệp cùng tên
		frappe.db.set_value("File", {"file_url": url}, "file_url", "/private/files/kd-tb01.pdf")
		glu = frappe.get_doc("NC Technical Service", "GLU")
		glu.append("external_codes", {"source_system": "LIS", "external_code": "LIS-GLU"})
		glu.save()

	def test_G46_moi_tep_mau_nap_thu_va_ghi_duoc(self):
		self._world()
		self.assertEqual(len(REGISTRY), len(api.list_import_sets()))
		for key, s in REGISTRY.items():  # thứ tự khai báo: danh mục trước, số liệu sau
			with self.subTest(key):
				content = api.build_template_file(key)[1]
				tried = api.run_import(key, content, "thu")
				self.assertEqual(tried["errors"], [])
				done = api.run_import(key, content, "ghi")
				self.assertEqual(done["errors"], [])
				self.assertEqual(done["created"] + done["updated"] + done["unchanged"], 1)
				again = api.run_import(key, content, "ghi")
				self.assertEqual(again["created"], 0, s.label)
				if key == "nc_benchmark_price":  # giá tham chiếu không có mã: nạp lại bị báo trùng
					self.assertIn("trùng giá tham chiếu", again["errors"][0]["message"])
				else:
					self.assertEqual(again["errors"], [])
