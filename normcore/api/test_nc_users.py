"""NORM-115 T61 (AMD-NORM115-05): người dùng và ma trận quyền trên /nc, không nâng quyền được."""

import frappe
from frappe.tests.utils import FrappeTestCase

from normcore.api import nc_users
from normcore.core import permissions
from normcore.tests.utils import make_base, make_user

NEW = "n115u.moi@example.com"
SM = "n115u.sm@example.com"


class TestNcUsers(FrappeTestCase):
	def setUp(self):
		frappe.set_user("Administrator")
		self.department = make_base()[1]
		self.admin = make_user("n115u.admin@example.com", "NC Admin")
		self.auditor = make_user("n115u.aud@example.com", "NC Auditor")
		self.clinician = make_user("n115u.clin@example.com", "NC Clinician")
		self.norole = make_user("n115u.no@example.com")
		self.sm = make_user(SM, "NC Admin", "System Manager")

	def tearDown(self):
		frappe.set_user("Administrator")
		frappe.db.rollback()
		frappe.clear_cache()

	def _create(self, **kw):
		frappe.set_user(self.admin)
		args = {"full_name": "Nguyễn Thử", "roles": ["NC Clinician"], "email": NEW}
		return nc_users.save_user(**{**args, "new_password": frappe.generate_hash(length=14) + "aA1!", **kw})[
			"name"
		]

	def test_chi_quan_tri_goi_duoc(self):
		calls = (
			lambda: nc_users.list_users(),
			lambda: nc_users.get_user(self.clinician),
			lambda: nc_users.save_user("x", ["NC Admin"], name=self.clinician),
			lambda: nc_users.reset_password(self.clinician, "x"),
			lambda: nc_users.get_permission_matrix(),
			lambda: nc_users.set_permission("NC Item", "NC Clinician", "write", 1),
			lambda: nc_users.reset_permissions("NC Item"),
		)
		for user in (self.auditor, self.clinician, self.norole):
			frappe.set_user(user)
			for i, call in enumerate(calls):
				with self.assertRaises(frappe.PermissionError, msg=f"{user} {i}"):
					call()

	def test_tao_va_sua(self):
		name = self._create()
		doc = frappe.get_doc("User", name)
		self.assertEqual((doc.full_name, doc.user_type, doc.enabled), ("Nguyễn Thử", "System User", 1))
		self.assertIn("NC Clinician", [r.role for r in doc.roles])
		permissions.assign_department(name, self.department)
		got = nc_users.get_user(name)
		self.assertEqual([d["name"] for d in got["departments"]], [self.department])
		nc_users.save_user("Nguyễn Khác", ["NC Finance"], name=name, enabled=0)
		row = next(r for r in nc_users.list_users(txt="n115u.moi")["rows"] if r.name == name)
		self.assertEqual((row.full_name, row.roles, row.enabled), ("Nguyễn Khác", ["NC Finance"], 0))
		self.assertEqual(nc_users.list_users(txt="n115u.moi", enabled=1)["total"], 0)
		with self.assertRaises(frappe.ValidationError):
			self._create()  # trùng email

	def test_khong_nang_quyen(self):
		frappe.set_user(self.admin)
		for role in ("System Manager", "Administrator", "Script Manager"):
			with self.assertRaises(frappe.PermissionError):
				nc_users.save_user("x", ["NC Admin", role], name=self.clinician)
		self.assertFalse(nc_users.get_user(self.sm)["can_edit"])
		with self.assertRaises(frappe.PermissionError):
			nc_users.save_user("x", [], name=self.sm)
		with self.assertRaises(frappe.PermissionError):
			nc_users.reset_password(self.sm, "x")
		with self.assertRaises(frappe.DoesNotExistError):
			nc_users.reset_password("Administrator", "x")

	def test_khong_tu_khoa_minh(self):
		frappe.set_user(self.admin)
		with self.assertRaises(frappe.ValidationError):
			nc_users.save_user("x", ["NC Admin"], name=self.admin, enabled=0)
		with self.assertRaises(frappe.ValidationError):
			nc_users.save_user("x", ["NC Clinician"], name=self.admin)

	def test_giu_vai_tro_ngoai_normcore(self):
		frappe.get_doc("User", self.clinician).add_roles("Report Manager")
		frappe.set_user(self.admin)
		nc_users.save_user("x", ["NC Finance"], name=self.clinician)
		roles = {r.role for r in frappe.get_doc("User", self.clinician).roles}
		self.assertIn("Report Manager", roles)
		self.assertNotIn("NC Clinician", roles)

	def test_ma_tran_nc_admin_chi_xem(self):
		frappe.set_user(self.admin)
		matrix = nc_users.get_permission_matrix()
		self.assertFalse(matrix["can_edit"])
		self.assertEqual(
			next(r for r in matrix["rows"] if r["doctype"] == "NC Item")["cells"]["NC Auditor"], ["read"]
		)
		with self.assertRaises(frappe.PermissionError):
			nc_users.set_permission("NC Item", "NC Admin", "delete", 1)

	def test_ma_tran_auditor_luon_chi_doc(self):
		for ptype, value in (("write", 1), ("create", 1), ("delete", 1), ("read", 0)):
			with self.assertRaises(frappe.ValidationError):
				nc_users.set_permission("NC Item", "NC Auditor", ptype, value)
		with self.assertRaises(frappe.PermissionError):
			nc_users.set_permission("User", "NC Admin", "write", 1)

	def test_ma_tran_doi_va_tra_ve(self):
		cells = lambda: next(  # noqa: E731
			r for r in nc_users.get_permission_matrix()["rows"] if r["doctype"] == "NC Specialty"
		)
		before = cells()["cells"]
		self.assertNotIn("write", before["NC Clinician"])
		nc_users.set_permission("NC Specialty", "NC Clinician", "write", 1)
		self.assertTrue(cells()["custom"])
		self.assertIn("write", cells()["cells"]["NC Clinician"])
		self.assertTrue(frappe.has_permission("NC Specialty", "write", user=self.clinician))
		nc_users.reset_permissions("NC Specialty")
		self.assertEqual(cells()["cells"], before)
