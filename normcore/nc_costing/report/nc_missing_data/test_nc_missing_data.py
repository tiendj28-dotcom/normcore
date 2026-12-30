"""FEAT-037: báo cáo thiếu dữ liệu (FR-OUT-012; TC-CLS-39)."""

import frappe
from frappe.permissions import add_user_permission
from frappe.tests.utils import FrappeTestCase

from normcore.nc_costing.report.nc_missing_data.nc_missing_data import execute
from normcore.tests import cls_fixtures as fx
from normcore.tests.utils import make_user

FIN = "fin.miss37@normcore.test"
HEAD = "head.miss37@normcore.test"
CLIN = "clin.miss37@normcore.test"


class TestNCMissingDataReport(FrappeTestCase):
	def setUp(self):
		frappe.set_user("Administrator")
		self.addCleanup(frappe.db.rollback)
		self.world = fx.make_cls_golden()
		for u, r in ((FIN, "NC Finance"), (HEAD, "NC Department Head"), (CLIN, "NC Clinician")):
			make_user(u, r)
		self.filters = {
			"fiscal_year": 2026,
			"costing_date": "2026-12-31",
			"parameter_set": self.world.params.name,
			"price_category": "PC-GOLD",
		}

	def tearDown(self):
		frappe.set_user("Administrator")

	def _gaps(self, **extra):
		_cols, rows, _msg, _chart, _summary = execute({**self.filters, **extra})
		return sorted({(r["service"], r["kind"]) for r in rows})

	def test_khong_thieu_gi(self):
		_c, rows, msg, _ch, summary = execute(self.filters)
		self.assertEqual(rows, [])
		self.assertIn("Nothing is missing", msg)
		self.assertTrue(all(x["value"] == 0 for x in summary))

	def test_TC_CLS_39_ba_dich_vu_thieu(self):
		self.assertEqual(frappe.db.count("NC Costing Run"), 0)  # chạy được khi chưa có lần tính nào
		frappe.db.delete("NC Item Price", {"item": "THUOCX"})  # DV-TEST-A thiếu đơn giá
		frappe.db.delete("NC Service Volume", {"technical_service": "DV-TEST-B"})  # thiếu sản lượng
		frappe.delete_doc("NC QC Plan", "KHCL-GLU-B", force=True)  # hệ thống GLU-B thiếu kế hoạch chất lượng
		got = self._gaps()
		self.assertEqual(
			got,
			[
				("DV-TEST-A", "Thiếu đơn giá"),
				("DV-TEST-B", "Thiếu sản lượng"),
				("GLU", "Thiếu kế hoạch chất lượng"),
			],
		)
		self.assertEqual(frappe.db.count("NC Costing Run"), 0)  # không tạo bản ghi
		_c, _rows, _m, _ch, summary = execute(self.filters)
		self.assertEqual({x["label"]: x["value"] for x in summary}["Thiếu kế hoạch chất lượng"], 1)
		self.assertEqual(self._gaps(technical_service="GLU"), [("GLU", "Thiếu kế hoạch chất lượng")])
		self.assertEqual(self._gaps(kind="Thiếu sản lượng"), [("DV-TEST-B", "Thiếu sản lượng")])

	def _run(self, services=(), departments=()):
		return fx.make_run(
			self.world,
			title="Lần tính N3",
			costing_date="2026-12-31",
			scope_services=[{"technical_service": s} for s in services],
			scope_departments=[{"department": d} for d in departments],
		).name

	def test_N3_theo_lan_tinh_chi_liet_ke_dich_vu_trong_pham_vi(self):
		frappe.db.delete("NC Item Price", {"item": "THUOCX"})
		frappe.db.delete("NC Service Volume", {"technical_service": "DV-TEST-B"})
		one = self._run(services=["DV-TEST-B"])
		self.assertEqual(self._gaps(costing_run=one), [("DV-TEST-B", "Thiếu sản lượng")])
		by_dept = self._run(departments=[fx.DEPT])  # hai dịch vụ thiếu dữ liệu ở khoa khác
		self.assertEqual(self._gaps(costing_run=by_dept), [])
		everything = self._run()
		self.assertEqual(
			self._gaps(costing_run=everything),
			[("DV-TEST-A", "Thiếu đơn giá"), ("DV-TEST-B", "Thiếu sản lượng")],
		)
		# bộ lọc của người xem chỉ thu hẹp, không mở rộng phạm vi của lần tính
		self.assertEqual(self._gaps(costing_run=one, technical_service="DV-TEST-A"), [])
		# đầu vào để trống thì lấy của lần tính
		_c, rows, *_rest = execute({"costing_run": one})
		self.assertEqual([(r["service"], r["kind"]) for r in rows], [("DV-TEST-B", "Thiếu sản lượng")])

	def test_N3_luon_co_dich_vu_dang_loi_cua_lan_tinh(self):
		from normcore.api import costing as costing_api

		price = frappe.get_all("NC Item Price", {"item": "THUOCX"}, pluck="name")
		dates = {p: frappe.db.get_value("NC Item Price", p, "valid_from") for p in price}
		for p in price:
			frappe.db.set_value("NC Item Price", p, "valid_from", "2099-01-01")
		run = self._run(services=["DV-TEST-A"])
		frappe.set_user(FIN)
		costing_api.start_costing(run)
		self.assertEqual(frappe.db.get_value("NC Service Cost", {"costing_run": run}, "calc_status"), "Lỗi")
		self.assertEqual(self._gaps(costing_run=run), [("DV-TEST-A", "Thiếu đơn giá")])
		# đã bổ sung đơn giá mà chưa tính lại: dịch vụ vẫn hiện, kèm lý do lần tính đã ghi
		for p in price:
			frappe.db.set_value("NC Item Price", p, "valid_from", dates[p])
		_c, rows, *_rest = execute({**self.filters, "costing_run": run})
		self.assertEqual([(r["service"], r["kind"]) for r in rows], [("DV-TEST-A", "Lỗi tính giá")])
		self.assertIn("THUOCX", rows[0]["detail"])
		self.assertIn(run, rows[0]["detail"])

	def test_N3_khong_doc_duoc_lan_tinh_thi_bi_tu_choi(self):
		run = self._run(services=["DV-TEST-B"])
		add_user_permission("NC Department", fx.DEPT, HEAD)
		frappe.set_user(HEAD)
		if frappe.has_permission("NC Costing Run", "read", doc=run):
			self.fail("Trưởng khoa không được đọc lần tính giá")
		with self.assertRaises(frappe.PermissionError):
			execute({**self.filters, "costing_run": run})

	def test_truong_khoa_bi_ep_khoa(self):
		frappe.db.delete("NC Service Volume", {"technical_service": "DV-TEST-B"})
		add_user_permission("NC Department", fx.DEPT, HEAD)
		frappe.set_user(HEAD)
		self.assertEqual(self._gaps(), [])  # DV-TEST-B ở khoa khác: không thấy
		self.assertEqual(self._gaps(department=self.world.other_dept), [])  # đòi khoa ngoài quyền vẫn rỗng
		frappe.set_user("Administrator")
		add_user_permission("NC Department", self.world.other_dept, HEAD)
		frappe.set_user(HEAD)
		self.assertEqual(self._gaps(), [("DV-TEST-B", "Thiếu sản lượng")])

	def test_clinician_khong_mo_duoc(self):
		frappe.set_user(CLIN)
		with self.assertRaises(frappe.PermissionError):
			execute(self.filters)
		self.assertFalse(frappe.get_doc("Report", "NC Missing Data").is_permitted())
		frappe.set_user(FIN)
		self.assertTrue(frappe.get_doc("Report", "NC Missing Data").is_permitted())

	def test_query_report_run_theo_vai_tro(self):
		"""Qua đường của Desk (`frappe.desk.query_report.run`): quyền `report` của ref_doctype được kiểm."""
		from frappe.desk.query_report import run

		add_user_permission("NC Department", fx.DEPT, HEAD)
		users = {
			role: make_user(f"{key}.qr37@normcore.test", role)
			for key, role in (
				("aud", "NC Auditor"),
				("fin", "NC Finance"),
				("dir", "NC Director"),
				("clin", "NC Clinician"),
			)
		}
		users["NC Department Head"] = HEAD
		for role in ("NC Auditor", "NC Finance", "NC Director", "NC Department Head"):
			frappe.set_user(users[role])
			res = run("NC Missing Data", filters=self.filters)
			self.assertEqual(res["result"], [], role)
		frappe.set_user(users["NC Clinician"])
		with self.assertRaises(frappe.PermissionError):
			run("NC Missing Data", filters=self.filters)
