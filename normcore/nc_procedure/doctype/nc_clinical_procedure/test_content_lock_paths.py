"""NORM-94 YC-03: khóa nội dung quy trình ngoài "Nháp" trên mọi đường ghi (TC-WF-03, FR-WF-008, DI-07).
Mỗi đường phải bị từ chối VÀ giá trị trong CSDL không đổi (so CSDL, không chỉ mã lỗi)."""

import json

import frappe
from frappe.tests.utils import FrappeTestCase

from normcore.api import access
from normcore.tests.utils import make_base, make_procedure, make_user, to_state

DT = "NC Clinical Procedure"
STATES = ("Chờ hội đồng thẩm định", "Chờ ban hành", "Đã ban hành")
DENIED = (frappe.ValidationError, frappe.PermissionError)


class TestContentLockPaths(FrappeTestCase):
	def setUp(self):
		frappe.set_user("Administrator")
		self.service, self.dept, self.job = make_base()
		self.head = make_user("head.n94wf@normcore.test", "NC Department Head")
		access.assign_department(self.head, self.dept)
		frappe.db.set_value("NC Department", self.dept, "head_user", self.head)

	def tearDown(self):
		frappe.set_user("Administrator")
		frappe.db.rollback()

	def _proc(self, state):
		return to_state(make_procedure(self.service, self.dept, version=STATES.index(state) + 1), state)

	def _db(self, proc):
		return (
			frappe.db.get_value(DT, proc.name, "overview"),
			frappe.db.get_value("NC Procedure Step", {"parent": proc.name}, "description"),
			frappe.db.get_value("NC Procedure Resource", {"parent": proc.name}, "quantity"),
		)

	def _denied(self, fn, *a, **kw):
		frappe.db.savepoint("n94_lock")
		frappe.set_user(self.head)
		try:
			with self.assertRaises(DENIED):
				fn(*a, **kw)
		finally:
			frappe.set_user("Administrator")
			frappe.db.rollback(save_point="n94_lock")  # như một yêu cầu HTTP lỗi: huỷ phần đã ghi dở

	def test_TC_WF_03_khoa_noi_dung_qua_moi_duong_ghi(self):
		from frappe.client import save, set_value

		for state in STATES:
			with self.subTest(state=state):
				proc = self._proc(state)
				before = self._db(proc)
				step = frappe.db.get_value("NC Procedure Step", {"parent": proc.name}, "name")
				res = frappe.db.get_value("NC Procedure Resource", {"parent": proc.name}, "name")

				# 1. PUT REST: doc.update(data); doc.save() qua frappe.client.save
				d = frappe.get_doc(DT, proc.name).as_dict()
				d["overview"] = "Sửa trái phép"
				d["steps"][0]["description"] = "Sửa trái phép"
				self._denied(save, json.dumps(d, default=str))
				self.assertEqual(self._db(proc), before)

				# 2. set_value trên cha
				self._denied(set_value, DT, proc.name, "overview", "Sửa trái phép")
				self.assertEqual(self._db(proc), before)

				# 3. set_value trực tiếp trên dòng con
				self._denied(set_value, "NC Procedure Step", step, "description", "Sửa trái phép")
				self.assertEqual(self._db(proc), before)
				self._denied(set_value, "NC Procedure Resource", res, "quantity", 99)
				self.assertEqual(self._db(proc), before)

				# 4. dòng con tự lưu, không qua cha
				def save_child():
					row = frappe.get_doc("NC Procedure Step", step)
					row.description = "Sửa trái phép"
					row.save()

				self._denied(save_child)
				self.assertEqual(self._db(proc), before)
