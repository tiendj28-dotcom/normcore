"""NORM-103 (YC-01): test `create_norm_set`, `new_version` và thời điểm gỡ cờ "Cần cập nhật"
(FR-NORM-001, FR-NORM-012, FR-WF-011, DI-03; ASM-NORM103-01, 02)."""

import frappe

from normcore.api import norm as api
from normcore.api import test_procedure_norm_flag as flagmod
from normcore.api.test_procedure_revision import RevisionBase
from normcore.tests.utils import make_user

NS = "NC Norm Set"


def _as_user(user, fn, *a, **kw):
	frappe.set_user(user)
	try:
		return fn(*a, **kw)
	finally:
		frappe.set_user("Administrator")


def _lock_direct(name):
	ns = frappe.get_doc(NS, name)
	ns.status = "Đã khóa"
	ns.flags.allow_lock = True
	ns.save(ignore_permissions=True)


class TestNorm103CreateNormSet(RevisionBase):
	def test_NORM103_create_norm_set_tao_moi(self):
		res = _as_user(self.clin, api.create_norm_set, self.v1.name)
		ns = frappe.get_doc(NS, res["name"])
		self.assertEqual(ns.status, "Nháp")
		self.assertEqual(ns.version_no, 1)
		self.assertEqual(ns.needs_update, 0)
		self.assertFalse(ns.previous_version)
		self.assertEqual(len(ns.lines), len(self.v1.resources))

	def test_NORM103_create_norm_set_version_no_tang(self):
		first = _as_user(self.clin, api.create_norm_set, self.v1.name)["name"]
		_lock_direct(first)
		res = _as_user(self.clin, api.create_norm_set, self.v1.name)
		self.assertNotEqual(res["name"], first)
		self.assertEqual(frappe.db.get_value(NS, res["name"], "version_no"), 2)

	def test_NORM103_create_norm_set_tu_choi(self):
		proc = self.revise(self.clin)  # v2 ở Nháp
		with self.assertRaises(frappe.ValidationError):
			_as_user(self.clin, api.create_norm_set, proc["name"])
		with self.assertRaises(frappe.PermissionError):
			_as_user(self.auditor, api.create_norm_set, self.v1.name)


class TestNorm103Versioning(RevisionBase):
	edit_v2 = flagmod.TestNormFlag.edit_v2
	act = flagmod.TestNormFlag.act
	publish_v2 = flagmod.TestNormFlag.publish_v2

	def setUp(self):
		super().setUp()
		from normcore.nc_costing.doctype.nc_norm_set.nc_norm_set import make_norm_set

		self.sec = make_user("sec.n103@normcore.test", "NC Council Member")
		frappe.db.set_single_value("NC Settings", "council_secretary", self.sec)
		frappe.db.set_value("NC Department", self.dept, "head_user", self.head)
		self.src = make_norm_set(self.v1.name)

	def _publish_v2(self):
		self.v2 = self.edit_v2()
		self.publish_v2(self.v2)

	def _lock_via_api(self, name):
		frappe.db.set_value(NS, name, "status", "Đã xác nhận chuyên môn")
		fin = make_user("fin.n103@normcore.test", "NC Finance")
		_as_user(fin, api.lock_set, name)

	def test_NORM103_new_version_cung_quy_trinh_tao_ban_moi(self):
		_lock_direct(self.src)
		src_ids = {r.step_id: r.line_id for r in frappe.get_doc(NS, self.src).lines}
		res = _as_user(self.clin, api.new_version, self.src)
		new = frappe.get_doc(NS, res["name"])
		self.assertEqual((new.status, new.version_no), ("Nháp", 2))
		self.assertEqual(new.previous_version, self.src)
		self.assertEqual(new.needs_update, 0)
		self.assertEqual({r.step_id: r.line_id for r in new.lines}, src_ids)
		self.assertEqual(frappe.db.get_value(NS, self.src, "status"), "Đã khóa")
		again = _as_user(self.clin, api.new_version, self.src)
		self.assertEqual(again["name"], res["name"])
		self.assertEqual(frappe.db.count(NS, {"previous_version": self.src}), 1)

	def test_NORM103_new_version_cung_quy_trinh_tu_choi_bo_nhap(self):
		with self.assertRaises(frappe.ValidationError):
			_as_user(self.clin, api.new_version, self.src)

	def test_NORM103_new_version_giu_co_bo_cu(self):
		_lock_direct(self.src)
		self._publish_v2()
		self.assertEqual(frappe.db.get_value(NS, self.src, "needs_update"), 1)
		res = _as_user(self.clin, api.new_version, self.src)
		self.assertEqual(frappe.db.get_value(NS, res["name"], "needs_update"), 0)
		self.assertEqual(frappe.db.get_value(NS, self.src, "needs_update"), 1)
		self.assertEqual(frappe.db.get_value(NS, self.src, "status"), "Đã khóa")

	def test_NORM103_khoa_bo_moi_go_co_bo_cu(self):
		_lock_direct(self.src)
		self._publish_v2()
		note = frappe.db.get_value(NS, self.src, "step_change_note")
		self.assertTrue(note)
		new = _as_user(self.clin, api.new_version, self.src)["name"]
		self._lock_via_api(new)
		self.assertEqual(frappe.db.get_value(NS, new, ["status", "needs_update"]), ("Đã khóa", 0))
		self.assertEqual(frappe.db.get_value(NS, self.src, ["status", "needs_update"]), ("Đã thay thế", 0))
		self.assertEqual(frappe.db.get_value(NS, self.src, "step_change_note"), note)

	def test_NORM103_bo_nguon_nhap_giu_co(self):
		from normcore.nc_costing.doctype.nc_norm_set.nc_norm_set import make_norm_set

		_lock_direct(self.src)
		self._publish_v2()
		# bộ Nháp thứ hai cùng quy trình v1 (hệ thống không phân biệt) mang cờ
		draft = make_norm_set(self.v1.name)
		frappe.db.set_value(NS, draft, "needs_update", 1)
		new = _as_user(self.clin, api.new_version, self.src)["name"]
		self._lock_via_api(new)
		self.assertEqual(frappe.db.get_value(NS, draft, ["status", "needs_update"]), ("Nháp", 1))

	def test_NORM103_patch_go_co_bo_thay_the(self):
		from normcore.patches.clear_replaced_needs_update import execute

		_lock_direct(self.src)
		frappe.db.set_value(NS, self.src, {"status": "Đã thay thế", "needs_update": 1})
		from normcore.nc_costing.doctype.nc_norm_set.nc_norm_set import make_norm_set

		other = make_norm_set(self.v1.name)
		_lock_direct(other)
		frappe.db.set_value(NS, other, "needs_update", 1)
		execute()
		execute()
		self.assertEqual(frappe.db.get_value(NS, self.src, "needs_update"), 0)
		self.assertEqual(frappe.db.get_value(NS, other, "needs_update"), 1)
