"""NORM-115 T62 (AMD-NORM115-06): /nc có đủ dữ liệu, bộ lọc, tiện ích của Desk và không nới quyền."""

from io import BytesIO

import frappe
from frappe.tests.utils import FrappeTestCase
from openpyxl import load_workbook

from normcore.api import nc_data, nc_form
from normcore.core import permissions
from normcore.core.nc_personas import OPEN_SCREENS, PERSONAS, extra_screens
from normcore.tests.utils import make_base, make_user

SERVICE = "NC Technical Service"
ITEM = "NC Item"


class TestNcData(FrappeTestCase):
	def setUp(self):
		frappe.set_user("Administrator")
		self.service, self.department, _job = make_base()
		self.other = make_base("DV-N115-D", "KHOA-N115-D")[0]
		self.admin = make_user("n115d.admin@example.com", "NC Admin")
		self.resource = make_user("n115d.res@example.com", "NC Resource Manager")
		self.auditor = make_user("n115d.aud@example.com", "NC Auditor")
		self.document = make_user("n115d.doc@example.com", "NC Document Controller")
		self.clinician = make_user("n115d.clin@example.com", "NC Clinician")
		self.norole = make_user("n115d.no@example.com")
		permissions.assign_department(self.clinician, self.department)

	def tearDown(self):
		frappe.set_user("Administrator")
		frappe.db.rollback()
		frappe.response.pop("filecontent", None)

	def _items(self, n=2):
		names = []
		for i in range(n):
			doc = frappe.get_doc(
				{
					"doctype": ITEM,
					"item_code": f"VT-N115D-{i}",
					"item_name": f"Vật tư {i}",
					"item_type": "Vật tư tiêu hao",
					"uom": "Cái",
					"is_active": 1,
				}
			)
			names.append(doc.insert().name)
		return names

	# ---- so Desk với /nc

	def test_du_moi_doctype_moi_truong_moi_bo_loc_cua_desk(self):
		"""Thêm DocType hay trường mới thì /nc tự có; test này hỏng nếu một thứ bị rơi."""
		wanted = set(frappe.get_all("DocType", {"module": ["like", "NC %"], "istable": 0}, pluck="name"))
		self.assertGreater(len(wanted), 30)
		self.assertEqual({d["doctype"] for d in nc_data.get_doctypes()}, wanted)
		for doctype in wanted:
			meta = frappe.get_meta(doctype)
			spec = nc_data.get_list_spec(doctype)
			shown = {f["fieldname"] for f in spec["fields"]} | {
				f["fieldname"].split(".")[0] for f in spec["child_fields"]
			}
			for df in meta.fields:
				if df.fieldtype in nc_form.LAYOUT or df.fieldtype == "Password" or df.hidden:
					continue
				self.assertIn(df.fieldname, shown, doctype)
				if df.in_standard_filter:
					self.assertIn(df.fieldname, spec["standard"], doctype)
				if df.in_list_view and df.fieldtype not in nc_form.TABLES:
					self.assertIn(df.fieldname, spec["columns"], doctype)
			record = {
				f["fieldname"] for f in nc_form._all_fields(nc_form._fields(doctype, {})) if f["fieldname"]
			}
			self.assertTrue(shown - {f[0] for f in nc_data.SYSTEM_FIELDS} <= record, doctype)

	def test_form_dich_vu_co_chuyen_khoa(self):
		frappe.set_user(self.document)
		fields = {f["fieldname"]: f for f in nc_form._all_fields(nc_form.get_form(SERVICE)["sections"])}
		self.assertEqual(fields["specialty"]["depends_on"], [])
		self.assertEqual(fields["catalog_code"]["link_by"], {"chapter": "specialty"})
		self.assertEqual(fields["catalog_code"]["fetch"]["specialty"], ("chapter", True))
		self.assertIn("legacy_codes", fields["catalog_code"]["search"])

	def test_bo_loc_lien_ket_khai_trong_doctype(self):
		sections = nc_form._fields("NC QC Plan", nc_form.FORMS["NC QC Plan"])
		cols = {c["fieldname"]: c for f in nc_form._all_fields(sections) for c in f.get("columns", ())}
		self.assertEqual(cols["qc_material"]["filters"], {"item_type": "Vật liệu nội kiểm"})

	# ---- quyền

	def test_nguoi_khong_co_quyen_bi_tu_choi(self):
		frappe.set_user(self.norole)
		self.assertEqual(nc_data.get_doctypes(), [])
		calls = (
			lambda: nc_data.get_list_spec(ITEM),
			lambda: nc_data.export_xlsx(ITEM, ["item_name"]),
			lambda: nc_data.get_activity(SERVICE, self.service),
			lambda: nc_data.get_record(SERVICE, self.service),
			lambda: nc_data.add_comment(SERVICE, self.service, "x"),
			lambda: nc_data.find_by_child(SERVICE, "departments.department", "=", self.department),
		)
		for i, call in enumerate(calls):
			with self.assertRaises(frappe.PermissionError, msg=str(i)):
				call()

	def test_loai_du_lieu_ngoai_normcore_bi_tu_choi(self):
		for doctype in ("User", "File", "NC Norm Line", "DocPerm", "", None):
			for call in (nc_data.get_list_spec, nc_data.get_record):
				with self.assertRaises(frappe.PermissionError, msg=str(doctype)):
					call(doctype)

	def test_auditor_chi_xem(self):
		name = self._items(1)[0]
		comment = nc_data.add_comment(ITEM, name, "của quản trị")
		todo = nc_data.assign(ITEM, name, self.resource)
		frappe.set_user(self.auditor)
		seen = nc_data.get_activity(ITEM, name)
		self.assertEqual((seen["can_act"], seen["can_write"]), (False, False))
		self.assertEqual(nc_data.get_record(ITEM, name)["values"]["item_name"], "Vật tư 0")
		calls = (
			lambda: nc_data.add_comment(ITEM, name, "x"),
			lambda: nc_data.delete_comment(comment),
			lambda: nc_data.attach_file(ITEM, name, "/private/files/x.pdf"),
			lambda: nc_data.assign(ITEM, name, self.resource),
			lambda: nc_data.close_assignment(todo),
			lambda: nc_data.search_people(ITEM, name),
			lambda: nc_data.set_tag(ITEM, name, "x"),
			lambda: nc_data.toggle_like(ITEM, name),
			lambda: nc_data.bulk_update(ITEM, [name], "item_name", "x"),
		)
		for i, call in enumerate(calls):
			with self.assertRaises(frappe.PermissionError, msg=str(i)):
				call()
		self.assertEqual(len(nc_data.bulk_delete(ITEM, [name])["errors"]), 1)
		self.assertTrue(frappe.db.exists(ITEM, name))

	def test_xoa_nhieu_dong_giu_dong_dang_dung_va_bao_ten_tieng_viet(self):
		for code in ("CK-N115D-1", "CK-N115D-2"):
			frappe.get_doc(
				{"doctype": "NC Specialty", "specialty_code": code, "specialty_name": code}
			).insert()
		frappe.db.set_value(SERVICE, self.service, "specialty", "CK-N115D-2")
		lang = frappe.local.lang
		self.addCleanup(setattr, frappe.local, "lang", lang)
		frappe.set_user(self.admin)
		frappe.local.lang = "vi"
		errors = nc_data.bulk_delete("NC Specialty", ["CK-N115D-1", "CK-N115D-2"])["errors"]
		self.assertFalse(frappe.db.exists("NC Specialty", "CK-N115D-1"))
		self.assertTrue(frappe.db.exists("NC Specialty", "CK-N115D-2"))
		self.assertEqual(len(errors), 1)
		self.assertIn(f"Dịch vụ kỹ thuật {self.service}", str(errors[0]))
		self.assertNotIn("NC Specialty", str(errors[0]))

	def test_xuat_excel_theo_quyen_va_khong_thanh_cong_thuc(self):
		name = self._items(1)[0]
		frappe.db.set_value(ITEM, name, "item_name", "=1+1")
		frappe.set_user(self.auditor)  # vai duy nhất có quyền xuất danh mục mặt hàng
		nc_data.export_xlsx(ITEM, ["item_name", "is_active", "khong_co"], [["name", "=", name]])
		sheet = load_workbook(BytesIO(frappe.response["filecontent"])).active
		rows = [[c.value for c in r] for r in sheet.iter_rows()]
		self.assertEqual(rows[1], [name, "=1+1", "Có"])
		self.assertEqual(sheet.cell(2, 2).data_type, "s")
		frappe.set_user(self.resource)
		self.assertFalse(nc_data.get_list_spec(ITEM)["can_export"])
		with self.assertRaises(frappe.PermissionError):
			nc_data.export_xlsx(ITEM, ["item_name"])

	# ---- tiện ích

	def test_loc_theo_bang_con(self):
		frappe.set_user(self.document)
		doc = frappe.get_doc(SERVICE, self.service)
		doc.set("departments", [{"department": self.department}])
		doc.save()
		found = nc_data.find_by_child(SERVICE, "departments.department", "=", self.department)
		self.assertIn(self.service, found)
		self.assertNotIn(self.other, found)
		with self.assertRaises(frappe.ValidationError):
			nc_data.find_by_child(SERVICE, "departments.parent", "=", "x")

	def test_sua_nhieu_dong_bao_loi_tung_dong(self):
		names = self._items()
		frappe.set_user(self.resource)
		got = nc_data.bulk_update(ITEM, [*names, "KHONG-CO"], "item_type", "Hóa chất")
		self.assertEqual([e["name"] for e in got["errors"]], ["KHONG-CO"])
		self.assertEqual({frappe.db.get_value(ITEM, n, "item_type") for n in names}, {"Hóa chất"})
		for bad in ("item_code", "owner", "khong_co"):
			with self.assertRaises(frappe.PermissionError):
				nc_data.bulk_update(ITEM, names, bad, "x")

	def test_xoa_nhieu_dong_dung_quyen(self):
		names = self._items()
		frappe.set_user(self.clinician)
		self.assertEqual(len(nc_data.bulk_delete(ITEM, names)["errors"]), 2)
		self.assertEqual(frappe.db.count(ITEM, {"name": ["in", names]}), 2)

	def test_lich_su_binh_luan_the_giao_viec(self):
		name = self._items(1)[0]
		frappe.set_user(self.resource)
		doc = frappe.get_doc(ITEM, name)
		doc.item_name = "Tên sau"
		doc.save(ignore_version=False)  # trong test, Frappe mặc định không ghi Version
		cid = nc_data.add_comment(ITEM, name, "<script>x</script>5 < 6")
		nc_data.set_tag(ITEM, name, "cần rà")
		nc_data.toggle_like(ITEM, name)
		got = nc_data.get_activity(ITEM, name)
		self.assertIn("Tên sau", [i["new"] for v in got["history"] for i in v["items"]])
		self.assertNotIn("<script", got["comments"][0]["text"])
		self.assertEqual((got["tags"], got["liked"]), (["cần rà"], True))
		todo = nc_data.assign(ITEM, name, self.admin, "Xem lại đơn vị")
		with self.assertRaises(frappe.ValidationError):
			nc_data.assign(ITEM, name, self.norole)  # không đọc được bản ghi
		self.assertFalse(frappe.db.exists("DocShare", {"share_name": name}))
		frappe.set_user(self.admin)
		self.assertIn(todo, [t["name"] for t in nc_data.my_assignments()])
		with self.assertRaises(frappe.PermissionError):
			nc_data.delete_comment(cid)  # của người khác
		nc_data.close_assignment(todo)
		self.assertEqual(frappe.db.get_value("ToDo", todo, "status"), "Closed")

	def test_nhan_ban(self):
		name = self._items(1)[0]
		frappe.set_user(self.resource)
		form = nc_form.get_form(ITEM, copy_from=name)
		self.assertIsNone(form["name"])
		self.assertEqual(form["values"]["item_name"], "Vật tư 0")

	# ---- màn mở thêm theo quyền

	def test_man_mo_them_dung_quyen_desk(self):
		from normcore.api import nc_portal

		def screens(user):
			frappe.set_user(user)
			return {s["id"]: s["read_only"] for s in nc_portal.get_boot()["screens"]}

		self.assertEqual(screens(self.norole), {})
		director = screens(make_user_as_admin("n115d.dir@example.com", "NC Director"))
		for sid in ("tc.gia.ss", "tc.tg.dn", "tc.tg.ss", "tc.ds.cp", "tc.ds.vc", "tc.tg.thieu"):
			self.assertIn(sid, director)
		self.assertTrue(director["tc.tg.kq"])
		finance = screens(make_user_as_admin("n115d.fin@example.com", "NC Finance"))
		self.assertFalse(finance["nl.mh"])  # Tài chính ghi được mặt hàng như trên Desk
		self.assertIn("bs.ds", finance)
		self.assertNotIn("tc.tg.kq", finance)  # đã có trong vai của mình
		self.assertNotIn("tc.ds.cp", screens(self.clinician))

	def test_bang_man_mo_them(self):
		nav = {n[0] for p in PERSONAS for n in p["nav"]} | {
			k for p in PERSONAS for ks in p.get("subnav", {}).values() for k in ks
		}
		for sid, _label, kind, source, write, _same in OPEN_SCREENS:
			self.assertTrue(sid in nav or sid == "tc.dm", sid)
			self.assertTrue(frappe.db.exists(kind, source), source)
			self.assertTrue(not write or frappe.db.exists("DocType", write), write)
		self.assertEqual(extra_screens(PERSONAS, lambda *a: True, lambda *a: True), [])


def make_user_as_admin(email, role):
	frappe.set_user("Administrator")
	return make_user(email, role)
