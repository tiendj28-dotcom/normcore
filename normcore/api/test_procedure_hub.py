"""API danh sách quy trình và việc của tôi (AMD-QTKT-UI-02): quyền, phạm vi khoa, nhóm trạng thái."""

import frappe

from normcore.api import procedure_hub as hub
from normcore.api import procedure_workflow as wf
from normcore.api.test_home import K2, HomeBase, K, _as
from normcore.tests.utils import fill_sections, make_procedure, make_user


class TestProcedureHub(HomeBase):
	def setUp(self):
		super().setUp()
		self._assign(self.service, K)
		self.proc = fill_sections(make_procedure(self.service, K))
		frappe.db.set_value("NC Clinical Procedure", self.proc.name, "owner", self.clin)

	def _names(self, user, **kw):
		return [r["name"] for r in _as(user, hub.get_procedures, search=self.service, **kw)["rows"]]

	def test_loc_theo_nhom_va_khoa(self):
		self.assertEqual(self._names(self.clin, group="draft"), [self.proc.name])
		self.assertEqual(self._names(self.clin, group="published"), [])
		self.assertEqual(self._names("Administrator", department=K2), [])

	def test_khoa_khac_khong_thay_ban_nhap(self):
		self.assertEqual(self._names(self.head2), [])

	def test_nhom_la_bi_tu_choi(self):
		with self.assertRaises(frappe.ValidationError):
			hub.get_procedures(group="khac")

	def test_khong_vai_tro_bi_chan(self):
		user = make_user("none.hub@normcore.test")
		for fn in (hub.get_procedures, hub.get_tasks, hub.get_services):
			with self.assertRaises(frappe.PermissionError):
				_as(user, fn)

	def test_the_viec_theo_nguoi(self):
		card = next(c for c in _as(self.clin, hub.get_tasks)["cards"] if c["name"] == self.proc.name)
		self.assertEqual((card["kind"], card["returned"]), ("draft", None))
		_as(self.clin, wf.apply_action, self.proc.name, "Gửi duyệt")
		card = next(c for c in _as(self.head, hub.get_tasks)["cards"] if c["name"] == self.proc.name)
		self.assertEqual(card["kind"], "approve")
		row = _as(self.head, hub.get_procedures, search=self.service)["rows"][0]
		self.assertTrue(row["waiting_since"])

	def test_dich_vu_kem_quy_trinh_dai_dien(self):
		row = _as(self.clin, hub.get_services, search=self.service)["rows"][0]
		self.assertEqual(
			(row["service"], row["procedure"], row["state"]), (self.service, self.proc.name, "Nháp")
		)
		self.assertEqual(len(row["dots"]), 4)
