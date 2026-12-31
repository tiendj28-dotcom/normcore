"""NORM-116 đợt 1, 2 (YC-01 đến YC-08, YC-10): chạy trên site."""

import io
from unittest.mock import patch

import frappe
from frappe.utils import add_days, nowdate
from openpyxl import Workbook

from normcore.api import access, nc_portal, norm_version, norm_view
from normcore.api import importer as importer_api
from normcore.api import library as library_api
from normcore.api import procedure as api
from normcore.api import procedure_hub as hub
from normcore.api import procedure_workflow as wf
from normcore.api.test_norm import NormBase
from normcore.api.test_procedure_ai import FakeProvider, enable_ai
from normcore.api.test_procedure_workflow import DT, WorkflowBase, _state
from normcore.core.importer import get_import_set, header_label
from normcore.nc_library.doctype.nc_legal_document.library_fixtures import make_legal_document
from normcore.procedure import ai_draft
from normcore.tests.utils import (
	fill_sections,
	make_base,
	make_cls_data,
	make_equipment,
	make_private_file,
	make_procedure,
	publish_procedure,
)

OTHER = "K-N116"


def _logs(user, name):
	return frappe.get_all(
		"Notification Log",
		{"for_user": user, "document_name": name},
		["subject", "read"],
		order_by="creation asc, name asc",
	)


def _as(user, fn, *args, **kw):
	frappe.set_user(user)
	try:
		return fn(*args, **kw)
	finally:
		frappe.set_user("Administrator")


class TestDuyetVaThongBao(WorkflowBase):
	def _unfill(self):
		"""Đưa bản đang chờ về đúng khung chưa điền, như dữ liệu đã lọt qua trước khi sửa."""
		self.proc.db_set(dict(ai_draft.SKELETON_SECTIONS), update_modified=False)
		frappe.db.set_value(
			"NC Procedure Step", {"parent": self.name}, "description", ai_draft.MISSING_DESCRIPTION
		)

	def test_YC01_khung_chua_dien_bi_chan_o_moi_cap_van_tu_choi_duoc(self):
		def blocked(user, action, **kw):
			before = _state(self.name)
			with self.assertRaises(frappe.ValidationError) as cm:
				self.act(user, action, **kw)
			text = str(cm.exception)
			for title in ai_draft.SECTION_KEYS.values():
				self.assertIn(f"Phần {title} còn", text)
			self.assertIn("Bước S001 (Bước 1) còn chỗ", text)
			self.assertEqual(_state(self.name), before)

		def refill():
			fill_sections(self.proc)
			frappe.db.set_value("NC Procedure Step", {"parent": self.name}, "description", "Đã soạn")

		self._unfill()
		blocked(self.clin, "Gửi duyệt")
		refill()
		self.act(self.clin, "Gửi duyệt")
		self._unfill()
		blocked(self.head, "Đồng ý")
		refill()
		self.act(self.head, "Đồng ý")
		self._unfill()
		blocked(self.sec, "Thông qua")
		refill()
		self.act(self.sec, "Thông qua")
		self._unfill()
		blocked(self.director, "Ban hành", decision_no="1/QĐ", effective_date="2026-01-01")
		self.act(self.director, "Từ chối", reason="Chưa điền")
		self.assertEqual(_state(self.name), "Nháp")

	def test_YC02_gui_lai_thi_truong_khoa_co_thong_bao_moi(self):
		self.act(self.clin, "Gửi duyệt")
		self.act(self.head, "Từ chối", reason="Thiếu bước")
		self.act(self.clin, "Gửi duyệt")
		rows = _logs(self.head, self.name)
		self.assertEqual([r.read for r in rows], [1, 0])
		self.assertEqual(rows[0].subject, rows[1].subject)
		self.act(self.head, "Từ chối", reason="Thiếu bước")
		self.assertEqual(sum("bị từ chối" in r.subject for r in _logs(self.clin, self.name)), 2)

	def test_YC02_nhac_duyet_da_doc_khong_nhac_lai(self):
		self.act(self.clin, "Gửi duyệt")
		day = add_days(nowdate(), 30)
		self.assertEqual(wf.send_approval_reminders(today=day), 1)
		frappe.db.set_value(
			"Notification Log", {"for_user": self.head, "document_name": self.name}, "read", 1
		)
		self.assertEqual(wf.send_approval_reminders(today=add_days(day, 1)), 0)
		self.assertEqual(sum("Nhắc duyệt" in r.subject for r in _logs(self.head, self.name)), 1)

	def test_YC02_email_theo_cung_quy_tac(self):
		with patch("normcore.core.notify._email") as mail:
			self.act(self.clin, "Gửi duyệt")
			self.act(self.head, "Từ chối", reason="x")
			self.act(self.clin, "Gửi duyệt")
			self.assertEqual(
				[c.args[0].for_user for c in mail.call_args_list], [self.head, self.clin, self.head]
			)

	def test_YC03_hop_thong_bao_tra_trang_thai_hien_tai(self):
		self.act(self.clin, "Gửi duyệt")
		frappe.get_doc(
			{
				"doctype": "ToDo",
				"allocated_to": self.head,
				"description": "Xem giúp",
				"reference_type": DT,
				"reference_name": self.name,
			}
		).insert(ignore_permissions=True)
		box = _as(self.head, nc_portal.get_inbox)
		got = [n["state"] for n in box["notifications"] if n["document_name"] == self.name]
		self.assertEqual(got, ["Chờ trưởng khoa duyệt"])
		got = [t["state"] for t in box["assigned"] if t["reference_name"] == self.name]
		self.assertEqual(got, ["Chờ trưởng khoa duyệt"])
		self.act(self.head, "Từ chối", reason="x")
		box = _as(self.clin, nc_portal.get_inbox)
		self.assertEqual(
			[n["state"] for n in box["notifications"] if n["document_name"] == self.name], ["Nháp"]
		)

	def test_YC04_viec_ra_soat_chi_cua_khoa_duoc_gan(self):
		make_base(service="DV-N116", department=OTHER)
		names = {}
		for dept, proc in (
			(self.dept, self.proc),
			(OTHER, fill_sections(make_procedure("DV-N116", OTHER))),
		):
			publish_procedure(proc, "QĐ-116", "2026-01-01")
			frappe.db.set_value(DT, proc.name, "needs_review", 1)
			names[dept] = proc.name

		def review(user):
			cards = _as(user, hub.get_tasks)["cards"]
			return {c["name"] for c in cards if c["kind"] == "review"} & set(names.values())

		with patch.object(hub, "MAX_CARDS", 500):
			self.assertEqual(review(self.clin), {names[self.dept]})
			self.assertEqual(review(self.head2), set())  # chưa được gán khoa nào
			self.assertEqual(review("Administrator"), set(names.values()))

	def test_YC05_chi_khoa_duoc_gan(self):
		make_base(service="DV-N116", department=OTHER)
		self.assertEqual([d.name for d in _as(self.clin, api.get_departments)], [self.dept])
		self.assertIn(OTHER, [d.name for d in _as("Administrator", api.get_departments)])
		text = "Bạn không thuộc khoa này nên không tạo được quy trình cho khoa."
		for fn, args in (
			(api.create_procedure, ("DV-N116", OTHER)),
			(api.prepare_ai_draft, ("DV-N116", OTHER)),
			(api.copy_procedure, (self.name, "DV-N116", OTHER)),
		):
			with self.assertRaises(frappe.PermissionError) as cm:
				_as(self.clin, fn, *args)
			self.assertEqual(str(cm.exception), text)
		self.assertFalse(frappe.db.exists(DT, {"department": OTHER}))
		for user in (self.auditor, self.finance):
			self.assertRaises(frappe.PermissionError, _as, user, api.get_departments)

	def _section(self, doc_number, guideline):
		doc = make_legal_document(doc_number, effective_date="2020-01-01", is_procedure_guideline=guideline)
		values = {
			"doctype": "NC Legal Section",
			"legal_document": doc.name,
			"section_no": "Điều 3",
			"heading": "Phụ cấp zyxwthử",
			"plain_text": "Nội dung zyxwthử",
		}
		return frappe.get_doc(values).insert(ignore_permissions=True).name

	def test_YC06_nguon_soan_chi_lay_van_ban_huong_dan(self):
		make_base(service="DV-N116", department=self.dept)
		decree, guide = self._section("192/THU/NĐ-CP", 0), self._section("9/THU/QĐ-BYT", 1)
		enable_ai()
		# tìm theo số hiệu: chỉ mục toàn văn của InnoDB không thấy dòng chưa commit
		for number, want in (("192/THU/NĐ-CP", []), ("9/THU/QĐ-BYT", [guide])):
			found = _as(self.clin, api.search_extra_sources, number, "DV-N116")
			self.assertEqual([r["name"] for r in found], want)
		general = _as(self.clin, library_api.search_sections, "192/THU/NĐ-CP")["rows"]
		self.assertEqual([r["section"] for r in general], [decree])
		provider = FakeProvider({})
		with patch("normcore.ai.gateway.get_provider", return_value=provider):
			with self.assertRaises(frappe.ValidationError) as cm:
				_as(self.clin, api.start_ai_draft, "DV-N116", self.dept, "yc", extra_sections=[decree])
		self.assertIn("không thuộc văn bản hướng dẫn quy trình kỹ thuật", str(cm.exception))
		self.assertEqual(provider.calls, [])

	def test_YC07_khong_nguon_chi_tao_khung_trong(self):
		make_base(service="DV-N116", department=self.dept)
		enable_ai()
		logs = frappe.db.count("NC AI Log")
		provider = FakeProvider({})
		args = ("DV-N116", self.dept, "yc")
		with patch("normcore.ai.gateway.get_provider", return_value=provider):
			with self.assertRaises(api.NoSourceError) as cm:
				_as(self.clin, api.start_ai_draft, *args)
			job = _as(self.clin, api.start_ai_draft, *args, confirm_no_source=1)["job_id"]
			state = _as(self.clin, api.get_ai_draft_status, job)
		self.assertEqual(
			str(cm.exception),
			"Dịch vụ chưa có văn bản hướng dẫn còn hiệu lực. Hệ thống chỉ tạo khung trống, bác sĩ tự soạn nội dung.",
		)
		self.assertEqual((state["status"], state.get("skeleton")), ("done", 1), state)
		doc = frappe.get_doc(DT, state["procedure"])
		self.assertTrue(all(s.description.startswith("[Cần điền]") for s in doc.steps))
		self.assertEqual((provider.calls, frappe.db.count("NC AI Log")), ([], logs))


class TestPhienBanDinhMuc(NormBase):
	def test_YC08_ban_nhap_cu_khong_chan_phien_ban_moi(self):
		override = frappe.get_hooks("override_whitelisted_methods")["normcore.api.norm.new_version"]
		self.assertEqual(override[-1], "normcore.api.norm_version.new_version")
		v1 = self.make_set()
		frappe.set_user("Administrator")
		src = frappe.get_doc("NC Norm Set", v1)
		v2 = frappe.copy_doc(src)
		v2.update({"version_no": 2, "status": "Nháp"})
		v2.flags.norm_action = "new_version"
		v2.flags.from_procedure = True
		v2.insert(ignore_permissions=True)
		frappe.db.set_value("NC Norm Set", v2.name, "status", "Đã khóa")
		before = frappe.get_doc("NC Norm Set", v1).as_json()

		frappe.set_user(self.head)
		self.assertIsNone(norm_view.get_norm_view(v2.name)["doc"]["open_version"])
		v3 = norm_version.new_version(v2.name)["name"]
		doc = frappe.get_doc("NC Norm Set", v3)
		self.assertEqual((doc.version_no, doc.previous_version, doc.status), (3, v2.name, "Nháp"))
		self.assertEqual([r.line_id for r in doc.lines], [r.line_id for r in v2.lines])
		self.assertEqual(norm_view.get_norm_view(v2.name)["doc"]["open_version"]["name"], v3)
		again = norm_version.new_version(v2.name)
		self.assertEqual(again["name"], v3)
		self.assertIn(v3, again["message"])
		self.assertFalse(
			frappe.db.exists("NC Norm Set", {"technical_service": self.service, "version_no": 4})
		)
		self.assertEqual(frappe.get_doc("NC Norm Set", v1).as_json(), before)


class TestNapThu(frappe.tests.utils.FrappeTestCase):
	def setUp(self):
		frappe.set_user("Administrator")

	def tearDown(self):
		frappe.set_user("Administrator")
		frappe.db.rollback()

	def _file(self, key, *rows):
		columns = get_import_set(key).columns
		wb = Workbook()
		wb.active.append([header_label(c) for c in columns])
		for row in rows:
			wb.active.append([row.get(c.fieldname) for c in columns])
		buf = io.BytesIO()
		wb.save(buf)
		return buf.getvalue()

	def _try(self, key, *rows):
		doctypes = (
			get_import_set(key).doctype,
			"Notification Log",
			"Email Queue",
			"NC Audit Event",
			"Version",
		)
		count = lambda: [frappe.db.count(d) for d in doctypes]  # noqa: E731
		before, after_commit = count(), frappe.db.after_commit
		content = self._file(key, *rows)
		with patch("frappe.sendmail") as mail:
			dry = importer_api.run_import(key, content, "thu")
		mail.assert_not_called()
		self.assertEqual(count(), before)
		self.assertIs(frappe.db.after_commit, after_commit)
		self.assertFalse(frappe.flags.mute_emails)
		wrote = importer_api.run_import(key, content, "ghi")
		self.assertEqual(
			{k: v for k, v in dry.items() if k != "mode"}, {k: v for k, v in wrote.items() if k != "mode"}
		)
		return dry

	def test_YC10_ho_so_tuan_thu_het_han_truoc_ngay_thuc_hien(self):
		base = {
			"equipment": make_equipment().name,
			"record_type": "Kiểm định",
			"cycle_months": 12,
			"provider": "Trung tâm",
			"cost_per_time": 1000,
			"performed_on": "2026-01-10",
			"attachment": make_private_file(),
		}
		res = self._try(
			"nc_equipment_compliance",
			{**base, "record_code": "HS-N116-1", "expiry_date": "2027-01-10"},
			{**base, "record_code": "HS-N116-2", "expiry_date": "2025-01-10"},
		)
		self.assertEqual((res["created"], [e["row"] for e in res["errors"]]), (1, [3]), res["errors"])

	def test_YC10_he_thong_xet_nghiem_thieu_phut_chiem_may(self):
		make_cls_data()
		frappe.db.set_value("NC Equipment", "EQ_A", "allocation_basis", "Phút chiếm máy")
		base = {
			"technical_service": "GLU",
			"department": "HS-CLS",
			"main_equipment": "EQ_A",
			"volume_share_pct": 50,
		}
		res = self._try(
			"nc_test_system",
			{**base, "test_system_code": "GLU-N116A"},
			{**base, "test_system_code": "GLU-N116B", "machine_minutes_per_case": 2},
		)
		self.assertEqual((res["created"], [e["row"] for e in res["errors"]]), (1, [2]), res["errors"])
