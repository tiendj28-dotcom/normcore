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


class TestAuditorXuatHoSo(FrappeTestCase):
	"""NORM-105 H-07: NC Auditor xuất mọi loại hồ sơ; mỗi lần đúng một sự kiện "Xuất tệp" (FR-ACC-007, FR-AUD-004)."""

	AUD = "aud.n105@normcore.test"

	def setUp(self):
		from normcore.api import costing as costing_api
		from normcore.tests import costing_fixtures as cf

		frappe.set_user("Administrator")
		self.addCleanup(frappe.db.rollback)
		self.addCleanup(frappe.set_user, "Administrator")
		make_user(self.AUD, "NC Auditor")
		fin = make_user("fin.n105@normcore.test", "NC Finance")
		self.params, self.dept, self.sets = cf.make_golden_world()
		self.imp = cf.make_golden_allocation(self.dept)
		self.run = cf.make_golden_run(self.params, accounting_import=self.imp)
		frappe.set_user(fin)
		costing_api.start_costing(self.run.name)
		name = frappe.db.get_value(
			"NC Reconciliation Line", {"costing_run": self.run.name, "cost_category": "DRUG_SUPPLY"}
		)
		frappe.db.set_value("NC Reconciliation Line", name, "explanation", "Nhập thuốc chưa xuất kho")
		costing_api.lock_run(self.run.name)
		frappe.set_user("Administrator")
		self.cost = frappe.db.get_value(
			"NC Service Cost", {"costing_run": self.run.name, "technical_service": "DV-TEST-A"}
		)
		self.norm_set = frappe.db.get_value("NC Service Cost", self.cost, "norm_set")
		self.procedure = frappe.db.get_value("NC Clinical Procedure", {"technical_service": "DV-TEST-A"})
		self.assertTrue(self.procedure)

	def _count(self):
		return frappe.db.count("NC Audit Event", {"event_type": "Xuất tệp", "user": self.AUD})

	def _one_event(self, ref_doctype, ref_name, fn):
		before = self._count()
		frappe.set_user(self.AUD)
		frappe.response.pop("filecontent", None)
		frappe.local.response.pop("filecontent", None)
		try:
			fn()
		finally:
			frappe.set_user("Administrator")
		self.assertEqual(self._count(), before + 1, f"{ref_doctype} {ref_name}")
		last = frappe.get_all(
			"NC Audit Event",
			{"event_type": "Xuất tệp", "user": self.AUD},
			["ref_doctype", "ref_name"],
			order_by="creation desc, name desc",
			limit=1,
		)[0]
		self.assertEqual((last.ref_doctype, last.ref_name), (ref_doctype, ref_name))
		content = frappe.response.get("filecontent") or frappe.local.response.get("filecontent")
		self.assertTrue(content)

	def test_H07_auditor_xuat_ho_so_moi_loai(self):
		from unittest import mock

		from normcore.api import export
		from normcore.api import procedure_workflow as wf

		run, cost, ns = self.run.name, self.cost, self.norm_set
		self.assertTrue(ns)
		frappe.set_user(self.AUD)
		opts = export.get_export_options(run=run)
		frappe.set_user("Administrator")
		self.assertTrue(opts["norm_sets"])

		for ft in ("annex_ii", "annex_iii", "annex_iv", "annex_v", "price_comparison"):
			self._one_event("NC Costing Run", run, lambda ft=ft: export.export_file(ft, run=run))
		self._one_event(
			"NC Service Cost", cost, lambda: export.export_file("explanation_pdf", service_cost=cost)
		)
		for ft in ("norm_set_xlsx", "norm_set_pdf"):
			self._one_event("NC Norm Set", ns, lambda ft=ft: export.export_file(ft, norm_set=ns))
		# PDF quy trình: thay bộ dựng PDF để test không phụ thuộc wkhtmltopdf (như test_procedure_print)
		with mock.patch.object(wf, "_pdf_bytes", return_value=b"%PDF-1.4 thu"):
			self._one_event(
				"NC Clinical Procedure", self.procedure, lambda: wf.download_pdf(self.procedure)
			)
		self._one_event("NC Clinical Procedure", self.procedure, lambda: wf.download_docx(self.procedure))
		# gói hồ sơ: chỉ kiểm quyền, không chạy job nền
		frappe.set_user(self.AUD)
		with mock.patch.object(frappe, "enqueue") as enq:
			export.export_bundle(run)
		frappe.set_user("Administrator")
		enq.assert_called_once()

	def test_H07_auditor_xuat_danh_sach(self):
		from frappe.desk.reportview import export_query

		for dt in ("NC Costing Run", "NC Service Cost", "NC Clinical Procedure", "NC Price Proposal", "NC Norm Set"):
			frappe.set_user(self.AUD)
			frappe.response.pop("filecontent", None)
			frappe.local.form_dict = frappe._dict(
				doctype=dt, fields=json.dumps(["name"]), file_format_type="CSV", filters=json.dumps([])
			)
			export_query()
			self.assertTrue(frappe.response.get("filecontent"), dt)
		frappe.set_user("Administrator")


class TestAuditorLenhGhi(FrappeTestCase):
	"""NORM-105 H-07: 20 lệnh ghi đều bị chặn với NC Auditor; dữ liệu và nhật ký không đổi (TC-CLS-44)."""

	def setUp(self):
		from normcore.api import price_proposal
		from normcore.tests import proposal_fixtures as pf
		from normcore.tests.utils import make_param_set, publish_procedure

		frappe.set_user("Administrator")
		self.addCleanup(frappe.db.rollback)
		self.addCleanup(frappe.set_user, "Administrator")
		self.auditor = make_user("auditor.n105@normcore.test", "NC Auditor")
		fin = make_user(pf.FIN_USER, "NC Finance")
		self.run, _params, self.dept = pf.make_locked_golden_run(fin)
		self.param = make_param_set()
		self.published = frappe.db.get_value("NC Clinical Procedure", {"technical_service": "DV-TEST-A"})
		publish_procedure(frappe.get_doc("NC Clinical Procedure", self.published))
		from normcore.tests.utils import make_procedure

		self.draft = make_procedure("DV-TEST-A", self.dept, version=2).name
		self.norm_set = frappe.db.get_value("NC Service Cost", {"costing_run": self.run.name}, "norm_set")
		frappe.set_user(fin)
		self.proposal = price_proposal.create_proposal(self.run.name)["name"]
		frappe.set_user("Administrator")
		frappe.db.set_value("NC Price Proposal", self.proposal, "workflow_state", "Chờ phê duyệt")

	def test_H07_auditor_lenh_ghi_bi_chan(self):
		from normcore.api import access as access_api
		from normcore.api import importer as importer_api
		from normcore.api import item as item_api
		from normcore.api import norm as norm_api
		from normcore.api import price_proposal
		from normcore.api import procedure as procedure_api
		from normcore.api import procedure_workflow as wf
		from normcore.core import import_sets as _is  # noqa: F401
		from normcore.core import importer as importer_core
		from normcore.nc_costing.doctype.nc_norm_set.nc_norm_set import make_norm_set
		from normcore.tests.test_feat_039 import PRICE_SOURCE, WATCH, _snapshot
		from normcore.tests.utils import costing_run_inputs, ensure

		frappe.set_user("Administrator")
		proc = frappe.get_doc("NC Clinical Procedure", self.published)
		run = frappe.get_doc("NC Costing Run", self.run.name)
		ensure("NC Item", "item_code", "N105-ITEM", item_name="Mặt hàng n105", item_type="Thuốc", uom="viên")
		price = frappe.get_doc(
			{
				"doctype": "NC Item Price",
				"item": "N105-ITEM",
				"unit_price": 1000,
				"price_source": PRICE_SOURCE,
				"document_no": "CT-N105",
				"document_date": "2026-01-01",
				"valid_from": "2026-01-01",
			}
		).insert(ignore_permissions=True)
		set_key = next(iter(importer_core.REGISTRY))
		watch = WATCH + ("NC Price Proposal",)
		events_before = frappe.db.count("NC Audit Event")
		before = _snapshot(watch)
		ns_status = frappe.db.get_value("NC Norm Set", self.norm_set, "status")
		frappe.set_user(self.auditor)
		new_ns = frappe.get_doc("NC Norm Set", self.norm_set)
		run_name, param = run.name, self.param

		ops = {
			"make_norm_set": lambda: make_norm_set(self.published),
			"lock": new_ns.lock,
			"publish": proc.publish,
			"create_procedure": lambda: procedure_api.create_procedure("DV-TEST-B", self.dept),
			"save_sections": lambda: procedure_api.save_sections(self.published, "{}"),
			"add_step": lambda: procedure_api.add_step(self.published, "Thực hiện", "B", "d"),
			"run_costing": run.run_costing,
			"duplicate": param.duplicate,
			"import_file": lambda: importer_api.import_file(set_key, "/private/files/none.xlsx", "ghi"),
			"assign_department": lambda: access_api.assign_department(self.auditor, self.dept),
			"client.set_value": lambda: frappe.client.set_value(
				"NC Norm Set", self.norm_set, "status", "Nháp"
			),
			"client.insert": lambda: frappe.client.insert(
				{
					"doctype": "NC Costing Run",
					"title": "x",
					"fiscal_year": 2026,
					"parameter_set": param.name,
					**costing_run_inputs(),
				}
			),
			"client.delete": lambda: frappe.client.delete("NC Costing Run", run_name),
			"client.delete_event": lambda: frappe.client.delete(
				"NC Audit Event", frappe.get_all("NC Audit Event", pluck="name", limit=1)[0]
			),
			"verify_price": lambda: item_api.verify_price(price.name),
			"create_proposal": lambda: price_proposal.create_proposal(run_name),
			"proposal.apply_action": lambda: price_proposal.apply_action(self.proposal, "Phê duyệt"),
			"procedure.apply_action": lambda: wf.apply_action(self.draft, "Gửi duyệt"),
			"create_revision": lambda: procedure_api.create_revision(self.published),
			"new_version": lambda: norm_api.new_version(self.norm_set),
		}
		self.assertEqual(len(ops), 20)
		for label, op in ops.items():
			with self.subTest(op=label):
				with self.assertRaises(frappe.PermissionError):
					op()
		frappe.set_user("Administrator")
		self.assertEqual(_snapshot(watch), before)
		self.assertEqual(frappe.db.count("NC Audit Event"), events_before)
		self.assertEqual(frappe.db.get_value("NC Norm Set", self.norm_set, "status"), ns_status)
