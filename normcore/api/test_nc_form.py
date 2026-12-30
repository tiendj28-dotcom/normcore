"""NORM-115 T14 (AMD-NORM115-04): form chung của /nc giữ nguyên quyền, phạm vi khoa và ràng buộc của DocType."""

import frappe
from frappe.tests.utils import FrappeTestCase

from normcore.api import nc_form
from normcore.core import permissions
from normcore.tests.utils import make_base, make_user

ITEM = {"item_code": "VT-N115", "item_name": "Găng tay", "item_type": "Vật tư tiêu hao", "is_active": 1}


class TestNcForm(FrappeTestCase):
	def setUp(self):
		frappe.set_user("Administrator")
		self.service, self.department, _job = make_base()
		self.other_department = make_base("DV-N115-B", "KHOA-N115-B")[1]
		self.admin = make_user("n115f.admin@example.com", "NC Admin")
		self.resource = make_user("n115f.res@example.com", "NC Resource Manager")
		self.auditor = make_user("n115f.aud@example.com", "NC Auditor")
		self.clinician = make_user("n115f.clin@example.com", "NC Clinician")
		self.document = make_user("n115f.doc@example.com", "NC Document Controller")
		permissions.assign_department(self.clinician, self.department)

	def tearDown(self):
		frappe.set_user("Administrator")
		frappe.db.rollback()

	def _item_values(self, **kw):
		"""Giá trị hợp lệ cho mọi trường bắt buộc của NC Item, lấy từ chính cấu trúc form."""
		form = nc_form.get_form("NC Item")
		out = {}
		for f in nc_form._all_fields(form["sections"]):
			if f["reqd"] and f["editable"] and f["fieldname"] not in ITEM:
				options = [o for o in (f["options"] or "").split("\n") if o]
				number = f["fieldtype"] in ("Int", "Float", "Currency", "Percent")
				out[f["fieldname"]] = options[0] if f["fieldtype"] == "Select" else 1 if number else "Cái"
		return {**out, **ITEM, **kw}

	def _new_item(self):
		frappe.set_user(self.resource)
		return nc_form.save_form("NC Item", self._item_values())["name"]

	def test_them_va_sua_mat_hang(self):
		name = self._new_item()
		self.assertEqual(name, "VT-N115")
		nc_form.save_form("NC Item", {"reuse_count": "3"}, name)  # số gửi dạng chữ vẫn ép đúng kiểu
		self.assertEqual(frappe.db.get_value("NC Item", name, "reuse_count"), 3)
		form = nc_form.get_form("NC Item", name)
		self.assertTrue(form["can_write"])
		self.assertEqual(form["values"]["item_name"], "Găng tay")
		nc_form.save_form("NC Item", {"item_name": "Găng vô khuẩn"}, name, form["modified"])
		self.assertEqual(frappe.db.get_value("NC Item", name, "item_name"), "Găng vô khuẩn")
		nc_form.save_form("NC Item", {"item_code": "MA-KHAC"}, name)  # mã chỉ đặt lúc tạo
		self.assertEqual(frappe.db.get_value("NC Item", name, "item_code"), name)

	def test_auditor_chi_xem(self):
		name = self._new_item()
		frappe.set_user(self.auditor)
		self.assertFalse(nc_form.get_form("NC Item", name)["can_write"])
		with self.assertRaises(frappe.PermissionError):
			nc_form.save_form("NC Item", {"item_name": "x"}, name)
		for doctype in nc_form.FORMS:
			with self.assertRaises(frappe.PermissionError, msg=doctype):
				single = frappe.get_meta(doctype).issingle  # trang cấu hình: được xem, không được ghi
				nc_form.save_form(doctype, {}) if single else nc_form.get_form(doctype)
			with self.assertRaises(frappe.PermissionError, msg=doctype):
				nc_form.save_form(doctype, {})

	def test_vai_khong_co_quyen_khong_ghi_duoc(self):
		name = self._new_item()
		frappe.set_user(self.clinician)
		with self.assertRaises(frappe.PermissionError):
			nc_form.save_form("NC Item", {"item_name": "x"}, name)
		with self.assertRaises(frappe.PermissionError):
			nc_form.save_form("NC Settings", {"price_valid_months": 1})

	def test_doctype_ngoai_danh_sach_bi_tu_choi(self):
		for doctype in ("User", "NC Clinical Procedure", "NC Prompt Template", "NC Norm Set", "DocPerm"):
			with self.assertRaises(frappe.PermissionError):
				nc_form.get_form(doctype)
			with self.assertRaises(frappe.PermissionError):
				nc_form.save_form(doctype, {})

	def test_truong_chi_doc_va_truong_la_bi_bo_qua(self):
		name = self._new_item()
		price = nc_form.save_form(
			"NC Item Price",
			{
				"item": name,
				"unit_price": 1500,
				"price_source": "Hợp đồng",
				"document_no": "HD-1",
				"document_date": "2026-01-01",
				"valid_from": "2026-01-01",
				"verified_by": self.clinician,
				"owner": self.clinician,
				"docstatus": 1,
			},
		)["name"]
		doc = frappe.get_doc("NC Item Price", price)
		self.assertIsNone(doc.verified_by)
		self.assertEqual((doc.owner, doc.docstatus), (self.resource, 0))
		with self.assertRaises(frappe.ValidationError):  # FR-RES-016: xác minh cần tệp chứng từ
			nc_form.save_form("NC Item Price", {"verification_status": "Đã xác minh"}, price)

	def test_dich_vu_sua_va_gan_khoa(self):
		"""AMD-NORM115-05: chủ dự án yêu cầu /nc sửa, thêm được dịch vụ như Desk (trước đó chỉ gán khoa)."""
		frappe.set_user(self.document)
		frappe.db.set_value("NC Technical Service", self.service, "out_of_catalog", 1)
		form = nc_form.get_form("NC Technical Service", self.service)
		rows = [{"department": self.department}, {"department": self.other_department}]
		nc_form.save_form(
			"NC Technical Service",
			{"service_name": "Tên khác", "out_of_catalog": 0, "departments": rows},
			self.service,
			form["modified"],
		)
		doc = frappe.get_doc("NC Technical Service", self.service)
		self.assertEqual(
			(doc.service_name, doc.out_of_catalog), ("Tên khác", 1)
		)  # cờ danh mục chỉ đặt lúc tạo
		self.assertEqual({r.department for r in doc.departments}, {self.department, self.other_department})
		self.assertTrue(nc_form.get_form("NC Technical Service")["can_write"])
		frappe.set_user(self.clinician)
		with self.assertRaises(frappe.PermissionError):
			nc_form.get_form("NC Technical Service")

	def test_bang_con_giu_dong_cu(self):
		frappe.set_user(self.document)
		rows = [{"department": self.department}, {"department": self.other_department}]
		nc_form.save_form("NC Technical Service", {"departments": rows}, self.service)
		kept = nc_form.get_form("NC Technical Service", self.service)["values"]["departments"][1]
		nc_form.save_form("NC Technical Service", {"departments": [kept]}, self.service)
		after = nc_form.get_form("NC Technical Service", self.service)["values"]["departments"]
		self.assertEqual([r["name"] for r in after], [kept["name"]])

	def test_ban_ghi_vua_duoc_nguoi_khac_sua(self):
		name = self._new_item()
		with self.assertRaises(frappe.ValidationError):
			nc_form.save_form("NC Item", {"item_name": "x"}, name, "2000-01-01 00:00:00")

	def test_pham_vi_khoa_khi_ghi(self):
		"""Bác sĩ chỉ thêm được chương trình ngoại kiểm của khoa mình (FR-ACC-003)."""
		frappe.db.set_value("NC Technical Service", self.service, "is_paraclinical", 1)
		values = {"eqa_code": "NK-N115", "program_name": "NK", "provider": "TT", "rounds_per_year": 4}
		values.update(samples_per_round=2, services=[{"technical_service": self.service}])
		frappe.set_user(self.clinician)
		with self.assertRaises(frappe.PermissionError):
			nc_form.save_form(
				"NC EQA Program", {**values, "annual_fee": 1, "department": self.other_department}
			)
		name = nc_form.save_form(
			"NC EQA Program", {**values, "annual_fee": 1, "department": self.department}
		)["name"]
		self.assertEqual(frappe.db.get_value("NC EQA Program", name, "owner"), self.clinician)

	def test_cai_dat_van_giu_rang_buoc(self):
		frappe.set_user(self.admin)
		nc_form.save_form("NC Settings", {"price_valid_months": 18})
		self.assertEqual(frappe.db.get_single_value("NC Settings", "price_valid_months"), 18)
		with self.assertRaises(frappe.ValidationError):
			nc_form.save_form("NC Settings", {"price_valid_months": -1})

	def test_moi_form_dung_duoc(self):
		for doctype, config in nc_form.FORMS.items():
			if config.get("create", True):
				form = nc_form.get_form(doctype)
				self.assertTrue(nc_form._all_fields(form["sections"]), doctype)

	# ---- T61 ----

	def test_khoa_ai_khong_bao_gio_tra_ve(self):
		from frappe.utils.password import get_decrypted_password

		key = lambda: get_decrypted_password(  # noqa: E731
			"NC AI Settings", "NC AI Settings", field, raise_exception=False
		)
		field = next(
			f.fieldname for f in frappe.get_meta("NC AI Settings").fields if f.fieldtype == "Password"
		)
		secret = frappe.generate_hash(length=20)
		frappe.set_user(self.admin)
		nc_form.save_form("NC AI Settings", {field: secret})
		form = nc_form.get_form("NC AI Settings")
		self.assertNotIn(secret, frappe.as_json(form))
		row = next(f for f in nc_form._all_fields(form["sections"]) if f["fieldname"] == field)
		self.assertTrue(row["has_value"])
		nc_form.save_form("NC AI Settings", {field: None})  # để nguyên ô khóa thì giữ khóa cũ
		self.assertEqual(key(), secret)
		nc_form.save_form("NC AI Settings", {field: ""})
		self.assertFalse(key())

	def test_xoa_theo_quyen(self):
		frappe.set_user(self.admin)
		name = nc_form.save_form("NC Specialty", {"specialty_code": "CK-N115", "specialty_name": "Khoa thử"})[
			"name"
		]
		self.assertTrue(nc_form.get_form("NC Specialty", name)["can_delete"])
		for user in (self.auditor, self.clinician):
			frappe.set_user(user)
			with self.assertRaises(frappe.PermissionError):
				nc_form.delete_record("NC Specialty", name)
		frappe.set_user(self.admin)
		nc_form.delete_record("NC Specialty", name)
		self.assertFalse(frappe.db.exists("NC Specialty", name))
		with self.assertRaises(frappe.PermissionError):
			nc_form.delete_record("NC Settings", "NC Settings")
		with self.assertRaises(frappe.PermissionError):
			nc_form.delete_record("User", self.clinician)

	def test_du_lieu_hai_ben_dung_chung(self):
		"""Nhập ở /nc thì Desk mở, sửa, lưu được; sửa ở Desk thì /nc thấy ngay."""
		from frappe.desk.form.load import getdoc
		from frappe.desk.form.save import savedocs

		name = self._new_item()
		frappe.response.docs = []
		getdoc("NC Item", name)
		desk = frappe.response.docs[0]
		self.assertEqual((desk.item_name, desk.owner), ("Găng tay", self.resource))
		desk.item_name = "Găng sửa trên Desk"
		savedocs(frappe.as_json(desk.as_dict()), "Save")
		form = nc_form.get_form("NC Item", name)
		self.assertEqual(form["values"]["item_name"], "Găng sửa trên Desk")
		nc_form.save_form("NC Item", {"item_name": "Găng sửa trên nc"}, name, form["modified"])
		frappe.response.docs = []
		getdoc("NC Item", name)
		self.assertEqual(frappe.response.docs[0].item_name, "Găng sửa trên nc")
		# bản ghi tạo ở Desk
		new = frappe.new_doc("NC Item").update(self._item_values(item_code="VT-N115-D"))
		new = {**new.as_dict(), "name": "new-nc-item-1", "__islocal": 1}
		savedocs(frappe.as_json(new), "Save")
		self.assertEqual(nc_form.get_form("NC Item", "VT-N115-D")["values"]["item_name"], "Găng tay")

	def test_nguoi_dung_cua_khoa_chi_quan_tri(self):
		frappe.set_user(self.admin)
		self.assertIn(self.clinician, [u.name for u in nc_form.department_users(self.department)])
		self.assertIn(self.clinician, [u.name for u in nc_form.search_users("n115f.clin")])
		for user in (self.auditor, self.clinician, self.resource):
			frappe.set_user(user)
			with self.assertRaises(frappe.PermissionError):
				nc_form.search_users("a")
			with self.assertRaises(frappe.PermissionError):
				nc_form.department_users(self.department)
