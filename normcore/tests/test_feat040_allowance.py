"""FEAT-040 trên site: TC-ALW-01 đến TC-ALW-26 (AMD-ND192-01 mục 10). Số mong đợi lấy từ golden_allowance.py."""

import io
from decimal import Decimal as D

import frappe
from frappe.tests.utils import FrappeTestCase
from openpyxl import load_workbook

from normcore.api import allowance as allowance_api
from normcore.api import costing as costing_api
from normcore.api import export as export_api
from normcore.api import nc_form, norm, norm_allowance, norm_view
from normcore.costing import allowance as al
from normcore.exports.explanation import money0
from normcore.nc_costing.doctype.nc_allowance_rate_set.nc_allowance_rate_set import (
	ensure_state_rate_sets,
	link_legal_documents,
)
from normcore.nc_costing.doctype.nc_costing_run import allowance_inputs
from normcore.nc_costing.doctype.nc_norm_set.nc_norm_set import make_norm_set
from normcore.nc_library.doctype.nc_legal_document.library_fixtures import make_legal_document
from normcore.tests import accounting_fixtures as af
from normcore.tests import allowance_site_fixture as sf
from normcore.tests.golden import allowance_fixture as fx
from normcore.tests.utils import make_base, make_procedure, make_user, publish_procedure

ga = fx.ga
P1_OVER = {("P1", al.CHINH): 300000, ("P1", al.PHU): 200000, ("P1", al.GIUP_VIEC): 150000}


class Base(FrappeTestCase):
	def setUp(self):
		frappe.set_user("Administrator")
		self.addCleanup(self._back)
		sf.clear_group()

	def _back(self):
		frappe.set_user("Administrator")
		frappe.db.rollback()
		frappe.clear_document_cache("NC Settings", "NC Settings")

	def refuse(self, fn, *parts, exc=frappe.ValidationError):
		with self.assertRaises(exc) as cm:
			fn()
		for p in parts:
			self.assertIn(p, str(cm.exception))


class TestRateSets(Base):
	def _state(self, doc_no):
		return frappe.get_doc(sf.RATE_SET, {"is_system": 1, "doc_no": ["like", f"%{doc_no}%"]})

	def test_TC_ALW_01_hai_bo_muc_nha_nuoc(self):
		ensure_state_rate_sets()
		ensure_state_rate_sets()
		self.assertEqual(frappe.db.count(sf.RATE_SET, {"is_system": 1}), 2)
		nd, qd = self._state("192/2026"), self._state("73/2011")
		rate = lambda d: {(r.allowance_class, r.role): r.amount for r in d.surgery_rates}  # noqa: E731
		self.assertEqual((len(rate(nd)), len(rate(qd))), (24, 24))
		self.assertEqual(
			[rate(nd)[k] for k in (("P1", al.CHINH), ("T1", al.CHINH), ("T3", al.GIUP_VIEC))],
			[250000, 75000, 12000],
		)
		self.assertEqual(rate(qd)[("T1", al.CHINH)], 37500)
		nd.title = "Đổi tên"
		self.refuse(nd.save, "chỉ đọc")
		self.refuse(lambda: frappe.delete_doc(sf.RATE_SET, nd.name), "không xóa được")
		self.assertTrue(nc_form.get_form(sf.RATE_SET, nd.name)["frozen"])

	def test_TC_ALW_02_khai_va_doi_nhom(self):
		doc = frappe.get_doc("NC Settings")
		doc.update({"autonomy_group": "Nhóm 3", "facility_class": "II", "autonomy_doc_date": "2026-01-02"})
		self.refuse(doc.save, "Số văn bản phân loại")
		sf.set_group("Nhóm 3", "II")
		doc = frappe.get_doc("NC Settings")
		doc.update({"autonomy_group": "Nhóm 1", "autonomy_change_reason": ""})
		self.refuse(doc.save, "lý do")
		doc = frappe.get_doc("NC Settings")
		doc.update({"autonomy_group": "Nhóm 1", "autonomy_change_reason": "Quyết định phân loại mới"})
		doc.save()
		event = frappe.get_all(
			"NC Audit Event",
			{"ref_doctype": "NC Settings", "event_type": "Đổi cấu hình"},
			pluck="detail",
			order_by="creation desc",
		)[0]
		self.assertRegex(event, "Nhóm 3.* → .*Nhóm 1")

	def test_YC16_bo_trong_nhom_tu_chu_phai_co_ly_do(self):
		sf.set_group("Nhóm 3", "II", reason="Khai lần đầu")
		doc = frappe.get_doc("NC Settings")
		doc.autonomy_group = ""
		self.refuse(doc.save, "lý do")
		doc = frappe.get_doc("NC Settings")
		doc.update({"autonomy_group": "", "autonomy_change_reason": "Khai nhầm"})
		doc.save()
		doc = frappe.get_doc("NC Settings")
		self.assertFalse(
			any(
				doc.get(f)
				for f in ("autonomy_group", "facility_class", "autonomy_doc_no", "autonomy_doc_date")
			)
		)

	def test_YC14_bo_muc_lien_ket_van_ban_cung_so(self):
		ensure_state_rate_sets()
		name = self._state("73/2011").name
		frappe.db.set_value(sf.RATE_SET, name, "legal_document", None)
		doc = make_legal_document("73/2011/QĐ-TTg")
		self.assertEqual(frappe.db.get_value(sf.RATE_SET, name, "legal_document"), doc.name)
		other = make_legal_document("99/2011/QĐ-TTg")
		link_legal_documents()
		self.assertNotEqual(frappe.db.get_value(sf.RATE_SET, name, "legal_document"), other.name)

	def test_YC39_tai_chinh_khong_luu_duoc_bo_muc_nha_nuoc(self):
		user = make_user("alw.state@normcore.test", ["NC Finance"])
		source = lambda: next(  # noqa: E731
			f
			for s in nc_form.get_form(sf.RATE_SET)["sections"]
			for f in s["fields"]
			if f["fieldname"] == "source"
		)
		self.assertNotIn("hide_options", source())
		frappe.set_user(user)
		self.assertIn(al.STATE, source()["hide_options"][1])
		values = {"title": "Thử", "source": al.STATE, "doc_no": "1", "effective_from": "2026-08-01"}
		self.refuse(
			lambda: nc_form.save_form(sf.RATE_SET, values),
			"Chỉ quản trị được tạo, sửa bộ mức nhà nước",
			exc=frappe.PermissionError,
		)

	def test_TC_ALW_03_nhom_3_4_khong_vuot(self):
		for group in ("Nhóm 3", "Nhóm 4"):
			sf.set_group(group)
			self.refuse(sf.rate_set(P1_OVER).insert, "300.000", "200.000", "150.000", group)

	def test_TC_ALW_04_nhom_1_2_tu_quyet(self):
		for group in ("Nhóm 1", "Nhóm 2"):
			sf.set_group(group)
			rates = {**P1_OVER, ("T2", al.CHINH): 35000}
			self.refuse(sf.rate_set(rates, attachment=None).insert, "quy chế chi tiêu nội bộ")
			sf.rate_set(rates).insert().delete()

	def test_TC_ALW_05_muc_truc(self):
		sf.set_group("Nhóm 1")
		self.refuse(sf.rate_set(oncall={sf.CLASS_I: 300000}).insert, "thấp hơn")
		sf.rate_set(oncall={sf.CLASS_I: 400000}).insert().delete()
		sf.set_group("Nhóm 3")
		self.refuse(sf.rate_set(oncall={sf.CLASS_I: 400000}).insert, "đúng bằng")
		sf.rate_set(oncall={sf.CLASS_I: 325000}).insert()

	def test_TC_ALW_06_chong_lan_hieu_luc(self):
		sf.set_group("Nhóm 1")
		sf.rate_set({("T2", al.CHINH): 35000}, effective_to="2026-12-31").insert()
		self.refuse(sf.rate_set({("T2", al.CHINH): 36000}, "", "2026-12-31").insert, "chồng lấn")
		sf.rate_set({("T2", al.CHINH): 36000}, start="2027-01-01").insert()

	def test_TC_ALW_26_quyen(self):
		sf.set_group("Nhóm 1")
		own = sf.rate_set({("T2", al.CHINH): 35000}).insert().name
		frappe.set_user(make_user("alw.clin@normcore.test", "NC Clinician"))
		self.assertFalse(frappe.has_permission(sf.RATE_SET, "read", doc=own))
		self.assertRaises(frappe.PermissionError, allowance_api.get_state_rates)
		self.assertEqual(allowance_api.get_lowered_rates("Nhóm 3"), [])
		frappe.set_user("Administrator")
		frappe.set_user(make_user("alw.audit@normcore.test", "NC Auditor"))
		self.assertTrue(frappe.has_permission(sf.RATE_SET, "read", doc=own))
		for ptype in ("write", "create", "delete"):
			self.assertFalse(frappe.has_permission(sf.RATE_SET, ptype))
		frappe.set_user("Administrator")
		frappe.set_user(make_user("alw.fin@normcore.test", "NC Finance"))
		sf.rate_set({("T2", al.CHINH): 36000}, start="2028-01-01").update(
			{"source": al.HOSPITAL}
		)  # quyền tạo mức của đơn vị kiểm ở dòng dưới
		self.assertTrue(frappe.has_permission(sf.RATE_SET, "create"))
		self.refuse(
			sf.rate_set({("T2", al.CHINH): 1}, start="2030-01-01", source=al.STATE).insert,
			"quản trị",
			exc=frappe.PermissionError,
		)

	def test_bang_muc_nha_nuoc_cho_man_hinh(self):
		sf.set_group("Nhóm 3")
		got = allowance_api.get_state_rates("2026-07-14")
		self.assertEqual((got["surgery"]["P1|CHINH"], got["limited"]), (125000.0, True))
		self.assertEqual(allowance_api.get_state_rates("2026-07-15")["surgery"]["P1|CHINH"], 250000.0)
		self.assertIn("Nghị định 192/2026/NĐ-CP", got["note"])


class TestNormLines(Base):
	def _draft(self, cls):
		service, dept, _ = make_base("DV-ALW-1", "KHOA-ALW")
		frappe.db.set_value("NC Technical Service", service, "allowance_class", cls)
		proc = make_procedure(service, dept)
		publish_procedure(proc)
		return frappe.get_doc("NC Norm Set", make_norm_set(proc.name))

	def test_TC_ALW_10_dong_theo_ca_trong_dinh_muc(self):
		sf.set_group("Nhóm 3")
		ns = self._draft("P1")
		lines = {ln.allowance_role: ln for ln in ns.lines if ln.labor_basis == al.PER_CASE}
		self.assertEqual(set(lines), set(al.ROLES))
		chinh = lines[al.CHINH].line_id
		self.refuse(lambda: norm_allowance.confirm_allowance_line(ns.name, chinh), "số người")
		for role in (al.CHINH, al.PHU):
			norm.save_line(ns.name, {"hospital_qty": 2, "basis": "Quy trình"}, lines[role].line_id)
			norm_allowance.confirm_allowance_line(ns.name, lines[role].line_id)
		norm.save_line(
			ns.name,
			{"is_excluded": 1, "exclude_reason": "Không áp dụng", "basis": "Quy trình"},
			lines[al.GIUP_VIEC].line_id,
		)
		norm_allowance.confirm_allowance_line(ns.name, lines[al.GIUP_VIEC].line_id)
		data = norm_view.get_norm_view(ns.name)
		shown = {x["allowance_role"]: x for g in data["groups"] for x in g["lines"] if x["allowance_role"]}
		self.assertEqual(D(shown[al.CHINH]["cost"]["amount"]), D(500000))
		self.assertEqual(data["allowance"]["missing_roles"], [])
		for g in data["groups"]:
			for x in g["lines"]:
				if not x["allowance_role"] and not x["confirmed_by"]:
					norm.save_line(ns.name, {"basis": "Quy trình"}, x["line_id"])
					norm.confirm_line(ns.name, x["line_id"])
		norm.confirm_set(ns.name)
		self.assertEqual(frappe.db.get_value("NC Norm Set", ns.name, "status"), "Đã xác nhận chuyên môn")

	def test_TC_ALW_10_dich_vu_khong_huong_bi_tu_choi(self):
		ns = self._draft(al.NONE)
		self.assertFalse([ln for ln in ns.lines if ln.labor_basis == al.PER_CASE])
		ns.append(
			"lines",
			{
				"component": "LABOR",
				"labor_basis": al.PER_CASE,
				"allowance_role": al.CHINH,
				"hospital_qty": 1,
				"service_level": 1,
				"uom": "người",
				"basis": "Quy trình",
			},
		)
		ns.save()
		for ln in ns.lines:
			norm.save_line(ns.name, {"basis": "Quy trình"}, ln.line_id)
			confirm = norm_allowance.confirm_allowance_line if ln.allowance_role else norm.confirm_line
			confirm(ns.name, ln.line_id)
		self.refuse(lambda: norm.confirm_set(ns.name), "không có loại hưởng phụ cấp")

	def test_them_dong_con_thieu(self):
		ns = self._draft(al.NONE)
		frappe.db.set_value("NC Technical Service", "DV-ALW-1", "allowance_class", "T2")
		self.assertEqual(norm_allowance.add_allowance_lines(ns.name)["added"], 3)
		self.assertEqual(norm_allowance.add_allowance_lines(ns.name)["added"], 0)


class TestAccounting(Base):
	def setUp(self):
		super().setUp()
		af.make_centers()
		af.ensure_default_mapping()

	def test_TC_ALW_17_hai_cot_ke_toan(self):
		frappe.get_doc(
			{
				"doctype": "NC Cost Center",
				"cost_center_code": "K10",
				"cost_center_name": "Trung tâm K10",
				"center_type": "Lâm sàng",
			}
		).insert(ignore_if_duplicate=True)
		doc = af.make_import(content=af.make_xlsx(sf.accounting_rows(3), sf.HEADER))
		self.assertEqual(doc.error_count, 0, doc.import_errors)
		got = {
			(r.account_name, r.funding_source, r.cost_center): (r.cost_category, r.is_excluded)
			for r in doc.lines
		}
		name = "Phụ cấp phẫu thuật, thủ thuật"
		self.assertEqual(got[(name, sf.OWN_FUND, "K10")], (al.LABOR_SURGERY, 0))
		self.assertEqual(got[(name, sf.STATE_FUND, "K10")], (al.LABOR_SURGERY, 0))
		self.assertEqual(got[("Phụ cấp trực", sf.OWN_FUND, "K10")], (al.LABOR_ONCALL, 0))
		self.assertEqual(got[("Phụ cấp trực", sf.STATE_FUND, "K10")][1], 1)
		self.assertEqual(got[("Phụ cấp chống dịch", sf.OWN_FUND, "K10")][1], 1)
		self.assertEqual(got[("Tiền lương", sf.OWN_FUND, "K10")], ("LABOR", 0))
		bad = af.make_import(
			content=af.make_xlsx([["61111", "", "K10", 5, "Khoản lạ", "Nguồn lạ"]], sf.HEADER)
		)
		self.assertTrue(bad.error_count)
		old = af.make_import()
		self.assertEqual((old.error_count, old.lines[0].cost_category), (0, "LABOR"))
		form = nc_form.get_form("NC Costing Parameter Set")
		table = next(f for s in form["sections"] for f in s["fields"] if f["fieldname"] == "job_title_rates")
		hint = {c["fieldname"]: c["description"] for c in table["columns"]}
		self.assertIn("phụ cấp trực", hint["allowance_coefficient"])
		self.assertIn("phụ cấp trực", hint["other_annual_income"])


class TestCosting(Base):
	def setUp(self):
		super().setUp()
		self.params = sf.make_world()

	def _check(self, name):
		run = sf.make_scenario(self.params, name)
		self.assertEqual(run.status, "Đã tính", run.run_warnings)
		want = fx.golden_run(name)
		for service in ga.SERVICES:
			sc, w = sf.cost_of(run, service), want["services"][service]
			got = [
				sc.direct_labor,
				sc.direct_surgery,
				sc.surgery_state_funded,
				sc.alloc_labor,
				sc.alloc_oncall,
			]
			got += [sc.full_cost, sc.calculated_price, sc.rounded_price]
			exp = [
				w["labor"],
				w["allow"],
				w["state"],
				w["al_labor"],
				w["al_on"],
				w["full"],
				w["calc"],
				w["price"],
			]
			self.assertEqual([D(str(x or 0)).quantize(D("0.01")) for x in got], [D(x) for x in exp], service)
		return run, want

	def test_TC_ALW_12_kich_ban_A(self):
		run, _ = self._check("A")
		self.assertEqual(sf.cost_of(run, "DV-PT-1").rounded_price, 2902900)

	def test_TC_ALW_13_kich_ban_B(self):
		run, _ = self._check("B")
		self.assertEqual(sf.cost_of(run, "DV-PT-1").rounded_price, 3123400)

	def test_TC_ALW_14_kich_ban_C(self):
		run, _ = self._check("C")
		self.assertEqual((run.surgery_state_pct, sf.cost_of(run, "DV-PT-1").rounded_price), (40, 2256100))

	def test_TC_ALW_15_kich_ban_D(self):
		run, _ = self._check("D")
		self.assertEqual((run.surgery_state_pct, sf.cost_of(run, "DV-PT-1").rounded_price), (100, 1285900))

	def test_TC_ALW_20_kich_ban_E(self):
		run, _ = self._check("E")
		got = {s: sf.cost_of(run, s).alloc_oncall or 0 for s in ga.SERVICES}
		self.assertEqual(got, {"DV-PT-1": 0, "DV-TT-1": 0, "DV-KB-1": 0, "DV-NG-1": 20324.19})

	def test_TC_ALW_16_dich_vu_khong_phu_cap(self):
		for name in "ABCD":
			run = sf.make_scenario(self.params, name)
			self.assertEqual(sf.cost_of(run, "DV-KB-1").rounded_price, 31700, name)

	def test_TC_ALW_21_doi_soat(self):
		for name in "ABCD":
			run = sf.make_scenario(self.params, name)
			row = frappe.get_doc(
				"NC Reconciliation Line", {"costing_run": run.name, "cost_category": al.LABOR_SURGERY}
			)
			costed, acc, pct, over = fx.golden_run(name)["recon"]
			self.assertEqual(
				(D(str(row.costed_amount)), D(str(row.accounting_amount)), D(str(row.variance_pct))),
				(costed, acc, pct),
				name,
			)
			self.assertEqual((bool(row.over_tolerance), row.cost_center, row.display_only), (over, None, 0))

	def test_TC_ALW_21_lech_chan_khoa_toan_vien_khong_chan_mot_khoa(self):
		sf.make_scenario(self.params, "A")
		imp = sf.make_accounting(1)
		frappe.db.set_value(
			"NC Accounting Import Total",
			{"parent": imp, "cost_category": al.LABOR_SURGERY},
			"amount",
			100000000,
		)
		for scope, blocks in (({}, True), ({"scope_departments": [{"department": fx.DEPT}]}, False)):
			run = sf.make_run(self.params, imp, **scope)
			run.run_costing()
			row = frappe.get_doc(
				"NC Reconciliation Line", {"costing_run": run.name, "cost_category": al.LABOR_SURGERY}
			)
			self.assertEqual((row.over_tolerance, bool(row.display_only)), (1, not blocks))
			view = costing_api.get_reconciliation(run.name)
			line = next(x for x in view["lines"] if x["cost_category"] == al.LABOR_SURGERY)
			self.assertEqual(line["needs_explanation"], blocks)
			self.assertEqual(line["cost_center_name"], "Toàn phạm vi tính giá")

	def test_TC_ALW_18_ty_le_ngan_sach(self):
		sf.set_group("Nhóm 3")
		imp = sf.make_accounting(3)
		run = sf.make_run(self.params, imp)
		self.assertEqual((run.surgery_state_pct_suggested, run.surgery_state_pct), (40, 40))
		self.refuse(lambda: sf.make_run(self.params, imp, surgery_state_pct=30), "lý do")
		run = sf.make_run(self.params, imp, surgery_state_pct=30, surgery_state_pct_reason="Theo quyết toán")
		self.assertEqual((run.surgery_state_pct, run.surgery_state_pct_suggested), (30, 40))
		sf.set_group("Nhóm 1")
		run = sf.make_run(self.params, imp)
		self.assertEqual(run.surgery_state_pct, 0)
		run.surgery_state_pct = 10
		self.refuse(run.save, "cố định")
		field = next(
			f
			for s in nc_form.get_form(sf.RUN, run.name)["sections"]
			for f in s["fields"]
			if f["fieldname"] == "surgery_state_pct"
		)
		self.assertIn("Nhóm 1", field["lock_when"])

	def test_ty_le_0_khi_tao_lan_tinh_khong_bi_doi_thanh_so_de_xuat(self):
		"""Nhập 0% lúc tạo: giữ 0% nếu có lý do, thiếu lý do thì báo; để trống mới lấy số đề xuất."""
		sf.set_group("Nhóm 3")
		imp = sf.make_accounting(3)
		self.refuse(lambda: sf.make_run(self.params, imp, surgery_state_pct=0), "lý do")
		reason = "Năm nay ngân sách không cấp"
		run = sf.make_run(self.params, imp, surgery_state_pct=0, surgery_state_pct_reason=reason)
		run.reload()
		self.assertEqual((run.surgery_state_pct, run.surgery_state_pct_suggested), (0, 40))
		self.assertEqual(run.surgery_state_pct_reason, reason)
		values = {
			f: run.get(f) for f in ("fiscal_year", "parameter_set", "accounting_import", "price_category")
		}
		values.update(title="Tạo ở giao diện mới", costing_date=str(run.costing_date), oncall_factor=None)
		made = nc_form.save_form(
			sf.RUN, {**values, "surgery_state_pct": 0, "surgery_state_pct_reason": reason}
		)["name"]
		self.assertEqual(frappe.db.get_value(sf.RUN, made, "surgery_state_pct"), 0)
		blank = nc_form.save_form(sf.RUN, {**values, "surgery_state_pct": None})["name"]
		self.assertEqual(frappe.db.get_value(sf.RUN, blank, "surgery_state_pct"), 40)
		run.run_costing()
		self.assertEqual(run.reload().surgery_state_pct, 0)

	def test_TC_ALW_19_he_so_quy_truc(self):
		want = {
			sf.CLASS_I: (2.807692, 1.524314),
			"II": (2.809524, 1.524602),
			"Còn lại": (2.8125, 1.52507),
		}
		sf.set_group("Nhóm 3")
		imp = sf.make_accounting(3)
		for facility, (y2025, y2026) in want.items():
			sf.set_group("Nhóm 3", facility)
			run = sf.make_run(self.params, imp)
			self.assertEqual((run.oncall_factor, run.oncall_factor_suggested), (y2026, y2026))
			run.fiscal_year = 2025
			self.assertEqual(allowance_inputs.suggest(run)["oncall_factor_suggested"], y2025)
		self.refuse(lambda: sf.make_run(self.params, imp, oncall_factor=1.2), "lý do")
		run = sf.make_run(self.params, imp, oncall_factor=1.2, oncall_factor_reason="Số trực đã theo mức mới")
		self.assertEqual(run.oncall_factor, 1.2)

	def test_YC12_tien_an_cua_don_vi_khong_lam_doi_he_so_quy_truc(self):
		sf.set_group("Nhóm 1")
		imp = sf.make_accounting(1)
		before = sf.make_run(self.params, imp).oncall_factor
		own = sf.rate_set(meal_support=60000).insert()
		self.assertEqual(own.meal_support, 0)
		frappe.db.set_value(sf.RATE_SET, own.name, "meal_support", 60000)  # bộ mức đã lưu trước khi sửa
		self.assertEqual((before, sf.make_run(self.params, imp).oncall_factor), (1.524314, 1.524314))

	def test_YC18_so_de_xuat_truoc_khi_luu(self):
		blank = allowance_api.suggest_run_inputs("2026-08-01", 2026)
		self.assertEqual((blank["group"], blank["fixed_pct"]), ("", False))
		sf.set_group("Nhóm 3")
		imp = sf.make_accounting(3)
		got = allowance_api.suggest_run_inputs(ga.COSTING_DATE.isoformat(), "2026", imp)
		run = sf.make_run(self.params, imp)
		self.assertEqual(
			(got["surgery_state_pct"], got["oncall_factor"]), (run.surgery_state_pct, run.oncall_factor)
		)
		sf.set_group("Nhóm 1")
		self.assertTrue(allowance_api.suggest_run_inputs("2026-08-01", 2026, imp)["fixed_pct"])
		user = make_user("alw.suggest@normcore.test", ["NC Clinician"])
		frappe.set_user(user)
		self.refuse(lambda: allowance_api.suggest_run_inputs(), exc=frappe.PermissionError)

	def test_YC38_he_so_0_bi_tu_choi(self):
		sf.set_group("Nhóm 3")
		imp = sf.make_accounting(3)
		for value in (0, -1):
			self.refuse(
				lambda v=value: sf.make_run(self.params, imp, oncall_factor=v, oncall_factor_reason="x"),
				"Hệ số quy đổi quỹ trực phải lớn hơn 0",
			)
		self.assertEqual(sf.make_run(self.params, imp, oncall_factor=None).oncall_factor, 1.524314)

	def test_TC_ALW_09_doi_nhom_khi_co_muc_vuot(self):
		sf.set_group("Nhóm 2")
		sf.rate_set(ga.HOSPITAL_SET["surgery"]).insert()
		self.assertEqual(len(allowance_api.get_lowered_rates("Nhóm 3")), 3)
		frappe.clear_messages()
		sf.set_group("Nhóm 3")
		self.assertIn("300.000", str(frappe.get_message_log()))
		run = sf.make_run(self.params, sf.make_accounting(3))
		run.run_costing()
		line = next(x for x in sf.cost_of(run, "DV-PT-1").lines if x.allowance_role == al.CHINH)
		self.assertEqual(line.unit_rate, 250000)
		self.assertIn(al.CAPPED_WARNING, run.reload().run_warnings)

	def test_TC_ALW_22_so_ke_toan_chua_tach(self):
		sf.set_group("Nhóm 3")
		imp = sf.make_accounting(3, split=False)
		run = sf.make_run(self.params, imp)
		self.refuse(run.run_costing, al.UNSPLIT_WARNING)
		run = sf.make_run(
			self.params, imp, surgery_split_confirmed=1, surgery_split_reason="Kế toán chưa theo dõi riêng"
		)
		self.assertEqual(run.run_costing(), "Đã tính")
		self.assertIn(al.UNSPLIT_WARNING, run.reload().run_warnings)

	def test_TC_ALW_22_chua_khai_nhom_thi_chan(self):
		run = sf.make_run(self.params, sf.make_accounting(3))
		self.refuse(run.run_costing, "Nhóm tự chủ tài chính")

	def test_TC_ALW_23_giai_trinh_phu_luc(self):
		run = sf.make_scenario(self.params, "C")
		sc = sf.cost_of(run, "DV-PT-1")
		data = costing_api.get_explanation(sc.name)
		lines = [x["allowance"] for s in data["direct_steps"] for x in s["lines"] if x["allowance"]]
		phu = next(x for x in lines if x["role_label"] == "Phụ")
		self.assertEqual(
			[
				phu[k]
				for k in ("people", "rate", "state_rate", "gross_amount", "state_funded_amount", "amount")
			],
			[5, 180000, 180000, 900000, 360000, 540000],
		)
		self.assertEqual(round(sum(x["share_pct"] for x in data["structure"])), 100)
		self.assertTrue(any(x["component"] == "LABOR_SURGERY" for x in data["structure"]))
		run.db_set("status", "Đã khóa")  # dựng dữ liệu: chỉ kiểm tệp xuất
		meta = export_api._meta("annex_ii", run.name, run.name)
		annex = export_api._annex_data(run, meta)
		ws = load_workbook(io.BytesIO(export_api.annex.build_annex_ii(annex)))["DV-PT-1"]
		rows = {r[1]: r[2] for r in ws.iter_rows(min_row=7, values_only=True) if r[1]}
		self.assertEqual(rows["Phụ cấp phẫu thuật, thủ thuật"], 924000)
		notes = {r[1]: r[4] for r in ws.iter_rows(min_row=7, values_only=True) if r[1]}
		self.assertGreater(sc.surgery_state_funded, 0)
		self.assertIn(money0(sc.surgery_state_funded), notes["Phụ cấp phẫu thuật, thủ thuật"])  # YC-13
		self.assertEqual(round(rows["Phụ cấp trực"], 2), sc.alloc_oncall)
		parts = [v for k, v in rows.items() if k.startswith("Chi phí ")]
		self.assertAlmostEqual(sum(parts), sc.full_cost, 2)
		ws = load_workbook(io.BytesIO(export_api.annex.build_annex_iii(annex))).worksheets[0]
		head = [c.value for c in ws[5]]
		self.assertEqual(head[5:8], ["Nhân công", "Phụ cấp phẫu thuật, thủ thuật", "Phụ cấp trực"])
		row = next(r for r in ws.iter_rows(min_row=6, values_only=True) if r[1] == "DV-PT-1")
		self.assertEqual(row[6], 924000)
		self.assertAlmostEqual(sum(row[5:12]), row[12], 2)
		self.assertFalse(row[13])

	def test_TC_ALW_24_khoa_roi_doi_cau_hinh(self):
		run = sf.make_scenario(self.params, "B")
		for name in frappe.get_all("NC Reconciliation Line", {"costing_run": run.name}, pluck="name"):
			frappe.db.set_value("NC Reconciliation Line", name, "explanation", "Đã rà")
		self.assertEqual(run.lock_costing(), "Đã khóa")
		run.reload()
		sf.set_group("Nhóm 4")
		doc = frappe.get_doc(sf.RATE_SET, {"source": al.HOSPITAL})
		doc.surgery_rates[0].amount = 100000
		doc.set("surgery_rates", doc.surgery_rates[:1])
		doc.save()
		res = run.verify_snapshot()
		self.assertTrue(res["ok"], res)
		self.assertEqual(sf.cost_of(run, "DV-PT-1").rounded_price, 3123400)
		self.assertEqual(frappe.db.get_value(sf.RUN, run.name, "autonomy_group"), "Nhóm 2")


class TestNoAllowance(Base):
	def test_TC_ALW_22_bo_dinh_muc_cu_van_tinh_co_canh_bao(self):
		params = sf.make_world(per_case=False)
		sf.set_group("Nhóm 3")
		run = sf.make_run(params, sf.make_accounting(3, split=False))
		self.assertEqual(run.run_costing(), "Đã tính")
		sc = sf.cost_of(run, "DV-PT-1")
		self.assertEqual(sc.calc_status, "Cảnh báo")
		self.assertIn(al.MISSING_WARNING, sc.calc_message)
		self.assertEqual(sf.cost_of(run, "DV-KB-1").calc_status, "Thành công")

	def test_TC_ALW_25_chua_khai_nhom_van_chay(self):
		params = sf.make_world(per_case=False)
		run = sf.make_run(params, sf.make_accounting(3, split=False))
		self.assertEqual(run.run_costing(), "Đã tính")
		sc = sf.cost_of(run, "DV-KB-1")
		self.assertEqual((sc.direct_surgery or 0, sc.alloc_oncall or 0), (0, 0))
