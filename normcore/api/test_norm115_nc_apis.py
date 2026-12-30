"""NORM-115 Đợt 2, 3: API mới của /nc, gồm vai không có quyền và NC Auditor."""

import frappe
from frappe.tests.utils import FrappeTestCase
from frappe.utils import add_days, nowdate

from normcore import setup
from normcore.api import equipment, home, item, nc_portal, norm_view, qc_plan
from normcore.api import price_proposal as pp
from normcore.nc_costing.doctype.nc_norm_set.nc_norm_set import make_norm_set
from normcore.tests import proposal_fixtures as pf
from normcore.tests.utils import ensure, make_base, make_procedure, make_user, publish_procedure


class NcCase(FrappeTestCase):
	def setUp(self):
		frappe.set_user("Administrator")
		self.service, self.dept, self.job = make_base("DV-N115-A", "KHOA-N115")
		self.dir = make_user("dir.n115@normcore.test", "NC Director")
		self.fin = make_user("fin.n115@normcore.test", "NC Finance")
		self.aud = make_user("aud.n115@normcore.test", "NC Auditor")
		self.res = make_user("res.n115@normcore.test", "NC Resource Manager")
		self.none = make_user("none.n115@normcore.test")

	def tearDown(self):
		frappe.set_user("Administrator")
		frappe.db.rollback()

	def as_user(self, user, fn, *args):
		frappe.set_user(user)
		try:
			return fn(*args)
		finally:
			frappe.set_user("Administrator")


class TestFunnel(NcCase):
	def test_C7_moi_khoa_mot_dong_dem_dung_muc(self):
		svc = frappe.get_doc("NC Technical Service", self.service)
		svc.append("departments", {"department": self.dept})
		svc.save(ignore_permissions=True)
		before = self._row(self.dir)
		self.assertEqual(before["total"], 1)
		self.assertEqual(sum(s["count"] for s in before["stages"]), 1)
		publish_procedure(make_procedure(self.service, self.dept), "QĐ-N115", "2026-01-01")
		after = self._row(self.dir)
		self.assertEqual(sum(s["count"] for s in after["stages"]), 1)
		self.assertNotEqual(
			[s["stage"] for s in before["stages"] if s["count"]],
			[s["stage"] for s in after["stages"] if s["count"]],
		)

	def _row(self, user):
		rows = self.as_user(user, home.get_department_funnel)
		return next(r for r in rows if r["department"] == self.dept)

	def test_khong_dang_nhap_bi_chan(self):
		with self.assertRaises(frappe.PermissionError):
			self.as_user("Guest", home.get_department_funnel)


class TestNormView(NcCase):
	def _norm_set(self):
		proc = publish_procedure(make_procedure(self.service, self.dept), "QĐ-N115", "2026-01-01")
		return make_norm_set(proc.name)

	def test_L9_C4_dong_co_don_vi_va_dem_dong_chua_xac_nhan(self):
		name = self._norm_set()
		for user in (self.fin, self.aud):  # kiểm soát nội bộ đọc được
			view = self.as_user(user, norm_view.get_norm_view, name)
			lines = [x for g in view["groups"] for x in g["lines"]]
			self.assertEqual([x["unit"] for x in lines if x["component"] == "LABOR"], ["giờ"])
			self.assertEqual(view["unconfirmed_count"], len(lines))
			self.assertEqual(view["doc"]["department_name"], "Khoa thử")
			self.assertIsNone(view["k_factor"])

	def test_khong_quyen_bi_chan(self):
		name = self._norm_set()
		with self.assertRaises(frappe.PermissionError):
			self.as_user(self.none, norm_view.get_norm_view, name)


class TestBatch(NcCase):
	def _item(self):
		code = "MH-N115"
		ensure("NC Item", "item_code", code, item_name="Thuốc thử", item_type="Thuốc", uom="viên")
		for source, price in (("Báo giá", 1200), ("Trúng thầu", 900)):
			frappe.get_doc(
				{
					"doctype": "NC Item Price",
					"item": code,
					"unit_price": price,
					"price_source": source,
					"document_no": "CT-N115",
					"document_date": "2026-01-01",
					"valid_from": "2026-01-01",
				}
			).insert()
		return code

	def test_T12_quyen_doc_don_gia_va_thiet_bi(self):
		self.assertEqual(self.as_user(self.res, item.get_effective_prices, "[]"), {})
		self.assertEqual(self.as_user(self.res, item.get_effective_prices, '["KHONG-CO"]'), {})
		self.assertEqual(self.as_user(self.res, equipment.get_indicative_rates, '["KHONG-CO"]'), {})
		with self.assertRaises(frappe.PermissionError):
			self.as_user(self.none, item.get_effective_prices, '["KHONG-CO"]')
		with self.assertRaises(frappe.PermissionError):
			self.as_user(self.none, equipment.get_indicative_rates, '["KHONG-CO"]')
		with self.assertRaises(frappe.PermissionError):
			self.as_user(self.none, qc_plan.list_plans)

	def test_T12_don_gia_hieu_luc_khop_ham_mot_mat_hang(self):
		code = self._item()
		got = self.as_user(self.res, item.get_effective_prices, frappe.as_json([code]))
		one = self.as_user(self.res, item.get_effective_price, code, nowdate())["price"]
		self.assertEqual(got[code]["unit_price"], one["unit_price"])
		self.assertEqual(float(got[code]["unit_price"]), 900)


class TestSearchAndInbox(NcCase):
	def test_T9_tim_quy_trinh_theo_ten_dich_vu(self):
		frappe.db.set_value("NC Technical Service", self.service, "service_name", "Chọc dò thử N115")
		proc = make_procedure(self.service, self.dept)
		found = self.as_user(self.dir, nc_portal.search, "dò thử N115")
		groups = {g["doctype"]: [r["name"] for r in g["rows"]] for g in found}
		self.assertIn(proc.name, groups["NC Clinical Procedure"])
		self.assertIn(self.service, groups["NC Technical Service"])
		self.assertEqual(self.as_user(self.dir, nc_portal.search, "x"), [])

	def test_T9_khong_quyen_khong_thay_gi(self):
		make_procedure(self.service, self.dept)
		self.assertEqual(self.as_user(self.none, nc_portal.search, "N115"), [])

	def test_T9_chi_danh_dau_thong_bao_cua_minh(self):
		def log(user):
			return (
				frappe.get_doc(
					{
						"doctype": "Notification Log",
						"for_user": user,
						"type": "Alert",
						"subject": "Thử N115",
						"document_type": "NC Clinical Procedure",
						"document_name": "X",
					}
				)
				.insert(ignore_permissions=True)
				.name
			)

		mine, other = log(self.dir), log(self.fin)
		box = self.as_user(self.dir, nc_portal.get_inbox)
		self.assertIn(mine, [n["name"] for n in box["notifications"]])
		self.assertNotIn(other, [n["name"] for n in box["notifications"]])
		self.assertEqual(self.as_user(self.dir, nc_portal.mark_read, frappe.as_json([mine, other])), 1)
		self.assertEqual(frappe.db.get_value("Notification Log", other, "read"), 0)
		self.assertEqual(self.as_user(self.dir, nc_portal.get_inbox)["unread"], box["unread"] - 1)
		with self.assertRaises(frappe.PermissionError):
			self.as_user("Guest", nc_portal.get_inbox)


class TestCurrentPrice(NcCase):
	def test_T10_gia_hien_hanh_trong_phuong_an(self):
		run, _params, _dept = pf.make_locked_golden_run(make_user(pf.FIN_USER, "NC Finance"))
		name = self.as_user(pf.FIN_USER, pp.create_proposal, run.name)["name"]
		first = {i["technical_service"]: i for i in self.as_user(pf.FIN_USER, pp.get_proposal, name)["items"]}
		self.assertIsNone(first["DV-TEST-A"]["current_price"])
		other = self.as_user(pf.FIN_USER, pp.create_proposal, run.name)["name"]
		svc = frappe.get_doc("NC Technical Service", "DV-TEST-A")
		svc.flags.price_history_write = True
		category = frappe.db.get_value("NC Price Proposal", name, "price_category")
		for price, day in ((300000, add_days(nowdate(), -5)), (1, add_days(nowdate(), 5))):
			svc.append(
				"approved_prices",
				{"price_category": category, "price": price, "effective_date": day, "price_proposal": other},
			)
		svc.save(ignore_permissions=True)
		row = next(
			i
			for i in self.as_user(pf.FIN_USER, pp.get_proposal, name)["items"]
			if i["technical_service"] == "DV-TEST-A"
		)
		self.assertEqual(float(row["current_price"]), 300000)
		self.assertEqual(float(row["diff_vs_current"]), float(row["proposed_price"]) - 300000)


class TestGlobalSearch(NcCase):
	def test_G27_them_danh_muc_khong_bo_cua_app_khac(self):
		doc = frappe.get_single("Global Search Settings")
		doc.set("allowed_in_global_search", [{"document_type": "ToDo"}])
		doc.save(ignore_permissions=True)
		setup.ensure_global_search()
		setup.ensure_global_search()  # chạy lại không thêm trùng
		have = [r.document_type for r in frappe.get_single("Global Search Settings").allowed_in_global_search]
		self.assertEqual(have, [*setup.GLOBAL_SEARCH_DOCTYPES, "ToDo"])
