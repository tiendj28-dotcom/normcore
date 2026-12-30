"""NORM-115 T71: phần máy chủ của các mục không gấp (N9, N10, N15, N16, N17, N18, L6, C10, C12)."""

import json

import frappe
from frappe.utils import add_days, nowdate

from normcore.api import costing, home, nc_form, norm_warnings, procedure_hub
from normcore.api import procedure_workflow as wf
from normcore.api.test_home import K2, HomeBase, K, _as
from normcore.api.test_norm115_nc_apis import NcCase
from normcore.nc_costing.doctype.nc_norm_set.nc_norm_set import make_norm_set
from normcore.tests import proposal_fixtures as pf
from normcore.tests.utils import make_procedure, publish_procedure

NS = "NC Norm Set"


class TestNormReady(NcCase):
	def _set(self):
		proc = publish_procedure(make_procedure(self.service, self.dept), "QĐ-T71", "2026-01-01")
		return make_norm_set(proc.name)

	def _confirm(self, name):
		doc = frappe.get_doc(NS, name)
		doc.status, doc.flags.norm_action = "Đã xác nhận chuyên môn", "confirm_set"
		doc.save(ignore_permissions=True)

	def test_N9_bo_trong_khong_xac_nhan_duoc(self):
		name = self._set()
		doc = frappe.get_doc(NS, name)
		doc.set("lines", [])
		doc.save(ignore_permissions=True)
		with self.assertRaisesRegex(frappe.ValidationError, "chưa có dòng nguồn lực"):
			self._confirm(name)
		self.assertEqual(len(norm_warnings.get_lock_warnings(name)["not_ready"]), 1)

	def test_N9_bo_lech_quy_trinh_khong_xac_nhan_duoc(self):
		name = self._set()
		self.assertEqual(norm_warnings.get_lock_warnings(name)["not_ready"], [])
		frappe.db.set_value(NS, name, "needs_update", 1)
		with self.assertRaisesRegex(frappe.ValidationError, "quy trình cũ"):
			self._confirm(name)
		self.assertEqual(frappe.db.get_value(NS, name, "status"), "Nháp")
		frappe.db.set_value(NS, name, "needs_update", 0)
		self._confirm(name)
		self.assertEqual(frappe.db.get_value(NS, name, "status"), "Đã xác nhận chuyên môn")


class TestFunnelSource(NcCase):
	def _rows(self):
		return {r["department"]: r for r in self.as_user(self.dir, home.get_department_funnel)}

	def _count(self, row, stage):
		return next(s["count"] for s in row["stages"] if s["stage"] == stage)

	def test_N10_dich_vu_chua_gan_khoa_co_dong_rieng_roi_ve_khoa_khi_co_quy_trinh(self):
		before = self._rows()
		self.assertGreaterEqual(before[""]["total"], 1)
		publish_procedure(make_procedure(self.service, self.dept), "QĐ-T71", "2026-01-01")
		after = self._rows()  # dịch vụ không khai khoa nhưng khoa đã ban hành quy trình
		self.assertEqual(after[self.dept]["total"], 1)
		self.assertEqual(self._count(after[self.dept], "procedure"), 1)
		self.assertEqual(after.get("", {"total": 0})["total"], before[""]["total"] - 1)

	def test_N10_da_ban_hanh_chua_den_ngay_hieu_luc_duoc_dem_rieng(self):
		publish_procedure(make_procedure(self.service, self.dept), "QĐ-T71", add_days(nowdate(), 30))
		row = self._rows()[self.dept]
		self.assertEqual(self._count(row, "no_procedure"), 1)
		self.assertEqual(row["not_effective"], 1)


class TestServicesByDepartment(HomeBase):
	def test_C10_loc_dich_vu_theo_khoa(self):
		self._assign(self.service, K, K2)
		get = lambda user, **kw: _as(user, procedure_hub.get_services, search=self.service, **kw)  # noqa: E731
		out = get("Administrator", department=K2)
		self.assertEqual([r["service"] for r in out["rows"]], [self.service])
		self.assertIn(K, [d["name"] for d in out["departments"]])
		self.assertEqual([d["name"] for d in get(self.clin)["departments"]], [K])
		with self.assertRaises(frappe.PermissionError):
			get(self.clin, department=K2)


class TestCouncilConclusion(HomeBase):
	def test_N18_ket_luan_co_nguoi_va_thoi_diem(self):
		proc = make_procedure(self.service, K)
		from normcore.core import audit

		self.assertIsNone(wf.get_review(proc.name)["council_conclusion"])
		audit.log_event(
			"Chuyển trạng thái",
			"NC Clinical Procedure",
			proc.name,
			"Chờ hội đồng thẩm định",
			"Chờ ban hành",
			detail="Đạt, nhất trí",
			user=self.sec,
		)
		row = wf.get_review(proc.name)["council_conclusion"]
		self.assertEqual((row["by"], row["text"]), (self.sec, "Đạt, nhất trí"))
		self.assertTrue(row["by_name"] and row["at"])


class TestCostingText(NcCase):
	def setUp(self):
		super().setUp()
		self.run, self.params, self.kdept = pf.make_locked_golden_run(self.fin)

	def test_N15_L6_giai_trinh_khong_con_ma_noi_bo(self):
		frappe.set_user(self.fin)
		for r in costing.get_run_results(self.run.name)["results"]:
			self.assertEqual(len(r["warnings"]), len(set(r["warnings"])))
			if r["calc_status"] == "Cảnh báo":
				self.assertTrue(r["warnings"])  # nhãn nào cũng nói được vì sao
			e = costing.get_explanation(r["name"])
			for text in [*r["warnings"], *e["messages"], *e["plain_notes"]]:
				self.assertNotRegex(text, r"\b(FR|FEAT|BR|TBD)-")
			self.assertFalse(set(e["messages"]) & set(e["plain_notes"]))
			self.assertTrue(e["header"]["department_name"])
			by_step = sum(s["total"] for s in e["direct_steps"])
			by_part = sum(g["total"] for g in e["direct_groups"])
			self.assertAlmostEqual(by_step, by_part, 4)
			for line in e["allocation_lines"]:
				self.assertNotRegex(line["component_label"], r"^[A-Z_]+$")

	def test_N16_tinh_trang_bo_tham_so_khop_voi_form(self):
		frappe.set_user(self.fin)
		name = self.run.parameter_set
		self.assertEqual(nc_form.get_frozen("NC Costing Parameter Set", json.dumps([name])), {name: True})
		self.assertTrue(nc_form.get_form("NC Costing Parameter Set", name)["frozen"])
		with self.assertRaises(frappe.PermissionError):
			self.as_user(self.none, nc_form.get_frozen, "NC Costing Parameter Set", [name])

	def test_C12_nhan_form_khong_mang_ma_noi_bo(self):
		form = self.as_user(self.fin, nc_form.get_form, "NC Costing Parameter Set", self.run.parameter_set)
		labels = [s["label"] for s in form["sections"]] + [
			f["label"] for s in form["sections"] for f in s["fields"]
		]
		self.assertIn("Loại chi phí tạm", labels)
		self.assertFalse([x for x in labels if "TBD" in x])
