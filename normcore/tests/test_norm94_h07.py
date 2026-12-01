"""NORM-94 H-07 (AMD-NORM94-01): NC Auditor được in, xuất, xem báo cáo; vẫn không ghi (FR-ACC-007, TC-CLS-44, TC-ACC-04)."""

import json

import frappe
from frappe.tests.utils import FrappeTestCase

from normcore.core import permissions as perms
from normcore.core import readonly
from normcore.tests.utils import make_base, make_chain_data, make_user

READ_FLAGS = ("read", "print", "export", "report")


class TestAuditorInXuat(FrappeTestCase):
	def setUp(self):
		frappe.set_user("Administrator")
		self.service, self.dept, _ = make_base()
		self.chain = make_chain_data(self.service, self.dept)
		self.auditor = make_user("auditor.n94@normcore.test", "NC Auditor")

	def tearDown(self):
		frappe.set_user("Administrator")
		frappe.db.rollback()

	def test_H07_auditor_in_xuat(self):
		# 1. cờ quyền ở DocType JSON: mọi DocType không phải bảng đơn có dòng NC Auditor đều đủ 4 cờ đọc
		missing = []
		for dt in perms.nc_doctypes():
			meta = frappe.get_meta(dt)
			if meta.issingle:
				continue
			rows = [p for p in meta.permissions if p.role == "NC Auditor" and not p.permlevel]
			if rows and not all(any(p.get(f) for p in rows) for f in READ_FLAGS):
				missing.append(dt)
		self.assertEqual(missing, [])
		self.assertEqual(perms.read_only_violations(), [])

		# 2. thao tác đọc ở mức quyền
		frappe.set_user(self.auditor)
		for dt in ("NC Norm Set", "NC Costing Run", "NC Service Cost", "NC Clinical Procedure"):
			for ptype in READ_FLAGS:
				self.assertTrue(frappe.has_permission(dt, ptype), f"{dt}: {ptype}")
		# 3. xuất danh sách (export_query) không còn 403
		frappe.local.form_dict = frappe._dict(
			doctype="NC Norm Set",
			fields=json.dumps(["name", "status"]),
			file_format_type="CSV",
			filters=json.dumps([]),
		)
		from frappe.desk.reportview import export_query

		export_query()  # trước NORM-94: PermissionError (403)
		self.assertTrue(frappe.response.get("filecontent"))
		# 4. mọi thao tác ghi vẫn bị từ chối
		for ptype in readonly.WRITE_PTYPES:
			for dt in ("NC Norm Set", "NC Costing Run"):
				self.assertFalse(frappe.has_permission(dt, ptype), f"{dt}: {ptype}")
		with self.assertRaises(frappe.PermissionError):
			frappe.get_doc({"doctype": "NC Costing Run", "title": "x"}).insert()
