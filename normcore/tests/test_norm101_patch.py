"""NORM-101 (ISSUE-08/YC-10): patch đóng thông báo "chờ …" đã cũ, dữ liệu như hiện trạng site."""

import frappe
from frappe.tests.utils import FrappeTestCase

from normcore.api import price_proposal as api
from normcore.patches import close_stale_notifications as patch
from normcore.tests import proposal_fixtures as pf
from normcore.tests.utils import make_base, make_procedure, make_user

PROC = "NC Clinical Procedure"
PROP = "NC Price Proposal"


def _log(user, dt, name, subject):
	return frappe.get_doc(
		{
			"doctype": "Notification Log",
			"type": "Alert",
			"document_type": dt,
			"document_name": name,
			"subject": subject,
			"for_user": user,
		}
	).insert(ignore_permissions=True)


class TestNORM101Patch(FrappeTestCase):
	def setUp(self):
		frappe.set_user("Administrator")
		self.service, self.dept, _ = make_base()
		self.dir = make_user("dir.n101@normcore.test", "NC Director")
		self.fin = make_user(pf.FIN_USER, "NC Finance")
		self.head = make_user("head.n101@normcore.test", "NC Department Head")
		self.head2 = make_user("head2.n101@normcore.test", "NC Department Head")
		self.run, self.params, _ = pf.make_locked_golden_run(self.fin)

	def tearDown(self):
		frappe.set_user("Administrator")
		frappe.db.rollback()

	def _proc(self, version, state):
		p = make_procedure(self.service, self.dept, version=version)
		frappe.db.set_value(PROC, p.name, "workflow_state", state)
		return p.name

	def _prop(self, state):
		frappe.set_user(self.fin)
		name = api.create_proposal(self.run.name)["name"]
		frappe.set_user("Administrator")
		frappe.db.set_value(PROP, name, "workflow_state", state)
		return name

	def _read(self, log):
		return frappe.db.get_value("Notification Log", log.name, "read")

	def test_close_stale_notifications(self):
		v1 = self._proc(11, "Đã thay thế")
		v2 = self._proc(12, "Đã ban hành")
		live = self._proc(13, "Chờ ban hành")
		a1 = self._prop("Đã duyệt")
		a2 = self._prop("Đã duyệt")
		wait = self._prop("Chờ khoa xác nhận")
		frappe.get_doc(
			{
				"doctype": "NC Proposal Dept Confirmation",
				"parent": wait,
				"parenttype": PROP,
				"parentfield": "department_confirmations",
				"department": self.dept,
				"confirmed_by": self.head,
			}
		).insert(ignore_permissions=True)
		stale = [
			_log(self.dir, PROC, v1, f"{v1}: chờ ban hành"),
			_log(self.dir, PROC, v2, f"{v2}: chờ ban hành"),
			_log(self.dir, PROC, v2, f"Nhắc duyệt: {v2} chờ ở 'Chờ ban hành' từ 01/01/2026"),
			_log(self.dir, PROP, a1, f"{a1}: chờ phê duyệt"),
			_log(self.dir, PROP, a2, f"{a2}: chờ phê duyệt"),
			_log(self.head, PROP, wait, f"{wait}: chờ khoa xác nhận"),
			_log(self.dir, PROC, "QT-KHONG-CON", "QT-KHONG-CON: chờ ban hành"),
		]
		keep = [
			_log(self.dir, PROC, live, f"{live}: chờ ban hành"),
			_log(self.head2, PROP, wait, f"{wait}: chờ khoa xác nhận"),
			_log(self.dir, PROC, v2, f"{v2}: đã ban hành"),
			_log(self.fin, PROP, a1, f"{a1}: đã duyệt"),
		]
		modified = {x.name: frappe.db.get_value("Notification Log", x.name, "modified") for x in stale + keep}
		self.assertEqual(patch.execute(), len(stale))
		for x in stale:
			self.assertEqual(self._read(x), 1, x.subject)
		for x in keep:
			self.assertEqual(self._read(x), 0, x.subject)
		for name, m in modified.items():
			self.assertEqual(frappe.db.get_value("Notification Log", name, "modified"), m)
		self.assertEqual(patch.execute(), 0)
