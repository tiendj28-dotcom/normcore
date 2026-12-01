"""In PDF, xuất DOCX quy trình (FR-PROC-010, FR-PROC-011; TC-PROC-07)."""

from unittest.mock import patch

import frappe

from normcore.api import procedure_workflow as wf
from normcore.api.test_procedure_workflow import DT, WorkflowBase
from normcore.exports.procedure_docx import docx_text
from normcore.tests.utils import make_user


class TestPrint(WorkflowBase):
	def html(self, name):
		return frappe.get_print(DT, name, print_format=wf.PRINT_FORMAT)

	def publish_via_flow(self):
		self.to_council()
		self.act(self.sec, "Thông qua")
		self.act(self.director, "Ban hành", decision_no="456/QĐ-BV", effective_date="2026-03-05")

	def _download(self, fn, user):
		frappe.set_user(user)
		try:
			fn(self.name)
			return frappe.local.response
		finally:
			frappe.set_user("Administrator")

	def test_TC_PROC_07_ban_nhap_co_du_thao(self):
		self.assertIn("DỰ THẢO", self.html(self.name))
		doc = frappe.get_doc(DT, self.name)
		self.assertIn("DỰ THẢO", docx_text(wf._docx_bytes(doc)))

	def test_TC_PROC_07_ban_ban_hanh_day_du(self):
		self.publish_via_flow()
		html = self.html(self.name)
		self.assertNotIn("DỰ THẢO", html)
		for s in (
			"456/QĐ-BV",
			"Phiên bản 1",
			"05/03/2026",
			"Người soạn",
			"Trưởng khoa",
			"Hội đồng chuyên môn",
			"Giám đốc",
		):
			self.assertIn(s, html)
		doc = frappe.get_doc(DT, self.name)
		text = docx_text(wf._docx_bytes(doc))
		self.assertNotIn("DỰ THẢO", text)
		for s in ("456/QĐ-BV", "Phiên bản 1", "05/03/2026"):
			self.assertIn(s, text)
		ctx = wf.get_print_context(doc)
		names = [s["user"] for s in ctx["signatures"]]
		self.assertTrue(all(names), names)  # cả bốn ô có người ký

	def test_TC_PROC_07_pdf_bat_dau_bang_pdf(self):
		resp = self._download(wf.download_pdf, self.clin)
		self.assertTrue(resp.filecontent.startswith(b"%PDF"))
		self.assertEqual(resp.filename, f"{self.name}.pdf")
		self.assertEqual(resp.type, "download")

	def test_TC_PROC_07_docx_va_ghi_xuat_tep(self):
		resp = self._download(wf.download_docx, self.clin)
		self.assertEqual(resp.filecontent[:2], b"PK")
		self.assertEqual(resp.filename, f"{self.name}.docx")
		events = frappe.get_all(
			"NC Audit Event", {"ref_name": self.name, "event_type": "Xuất tệp"}, pluck="detail"
		)
		self.assertEqual(events, [f"DOCX: {self.name}.docx"])

	def test_TC_PROC_07_quyen_tai(self):
		# Đối tượng kiểm là quyền, không phải bộ dựng PDF (kiểm riêng ở test_TC_PROC_07_pdf_bat_dau_bang_pdf):
		# thay bộ dựng để test không phụ thuộc wkhtmltopdf trên máy chạy test
		with patch.object(wf, "_pdf_bytes", return_value=b"%PDF-1.4 thu"):
			# Auditor tải được (ASM-007-09); Resource Manager đọc được quy trình thì tải được
			self.assertTrue(self._download(wf.download_pdf, self.auditor).filecontent.startswith(b"%PDF"))
		self.publish_via_flow()  # bản ban hành đọc công khai (FR-ACC-003)
		rm = make_user("rm.print@normcore.test", "NC Resource Manager")
		self.assertTrue(self._download(wf.download_docx, rm).filecontent)
		# người không đọc được quy trình
		nobody = make_user("nobody.print@normcore.test")
		frappe.set_user(nobody)
		self.assertRaises(frappe.PermissionError, wf.download_pdf, self.name)
		self.assertRaises(frappe.PermissionError, wf.download_docx, self.name)


class TestYC04PdfNhungAnh(WorkflowBase):
	publish_via_flow = TestPrint.publish_via_flow
	_download = TestPrint._download
	"""NORM-94 YC-04: Letter Head có ảnh /files/..., host_name trỏ cổng đóng: PDF vẫn dựng, HTML không còn src nội bộ."""

	def setUp(self):
		super().setUp()
		import os

		self.logo = frappe.get_site_path("public", "files", "n94_logo.png")
		os.makedirs(os.path.dirname(self.logo), exist_ok=True)
		import base64

		with open(self.logo, "wb") as f:  # PNG 1x1
			f.write(
				base64.b64decode(
					"iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR4nGNgYGD4DwABBAEAwS2OUAAAAABJRU5ErkJggg=="
				)
			)
		self.addCleanup(lambda: os.path.exists(self.logo) and os.remove(self.logo))
		frappe.get_doc(
			{
				"doctype": "Letter Head",
				"letter_head_name": "n94-lh",
				"is_default": 1,
				"source": "HTML",
				"content": '<div><img src="/files/n94_logo.png"><img src="/files/khong-co.png"></div>',
			}
		).insert(ignore_permissions=True)

	def test_YC04_pdf_nhung_anh_noi_bo(self):
		doc = frappe.get_doc(DT, self.name)
		html = wf._html(doc)
		self.assertNotIn('src="/files/', html)
		self.assertNotIn("/assets/", html)
		self.assertIn("data:image/png;base64,", html)
		old = frappe.conf.get("host_name")
		frappe.conf.host_name = "http://127.0.0.1:1"  # cổng đóng
		try:
			for publish in (False, True):
				if publish:
					self.publish_via_flow()
				resp = self._download(wf.download_pdf, self.clin)
				self.assertTrue(resp.filecontent.startswith(b"%PDF"))
		finally:
			frappe.conf.host_name = old


JINJA_ERPNEXT = (
	'{% set company_logo = frappe.db.get_value("Company", doc.company, "company_logo") %}'
	"<div>{{ doc.company }}</div>"
)


def pdf_text(data):
	import io
	import unicodedata

	from pypdf import PdfReader

	text = "\n".join(p.extract_text() or "" for p in PdfReader(io.BytesIO(data)).pages)
	return " ".join(unicodedata.normalize("NFC", text).split())  # wkhtmltopdf chèn tab giữa các từ


class TestNorm95Header(WorkflowBase):
	"""NORM-95 YC-04: PDF không lộ mã Jinja của Letter Head; header từ NC Settings; không Error Log."""

	publish_via_flow = TestPrint.publish_via_flow
	_download = TestPrint._download

	def make_letter_head(self, content, name="n95-lh"):
		frappe.get_doc(
			{
				"doctype": "Letter Head",
				"letter_head_name": name,
				"is_default": 1,
				"source": "HTML",
				"content": content,
			}
		).insert(ignore_permissions=True)

	def set_facility(self, name=None, logo=None):
		frappe.db.set_single_value("NC Settings", {"facility_name": name, "facility_logo": logo})

	def make_logo(self):
		import base64
		import os

		path = frappe.get_site_path("public", "files", "n95_logo.png")
		os.makedirs(os.path.dirname(path), exist_ok=True)
		with open(path, "wb") as f:
			f.write(
				base64.b64decode(
					"iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR4nGNgYGD4DwABBAEAwS2OUAAAAABJRU5ErkJggg=="
				)
			)
		self.addCleanup(lambda: os.path.exists(path) and os.remove(path))

	def test_NORM95_letterhead_jinja_khong_lo_ma(self):
		self.set_facility(None, None)
		self.make_letter_head(JINJA_ERPNEXT)
		doc = frappe.get_doc(DT, self.name)
		html = wf._html(doc)
		self.assertNotIn("{%", html)
		self.assertNotIn("{{", html)
		for publish in (False, True):
			if publish:
				self.publish_via_flow()
			resp = self._download(wf.download_pdf, self.clin)
			self.assertTrue(resp.filecontent.startswith(b"%PDF"))
			text = pdf_text(resp.filecontent)
			self.assertNotIn("{%", text)
			self.assertNotIn("{{", text)

	def test_NORM95_letterhead_render_duoc(self):
		self.set_facility(None, None)
		self.make_letter_head("<b>{{ letter_head.letter_head_name }}</b>")
		html = wf._html(frappe.get_doc(DT, self.name))
		self.assertIn("n95-lh", html)
		self.assertNotIn("{{", html)

	def test_NORM95_header_tu_nc_settings(self):
		self.make_logo()
		self.make_letter_head("<div>LETTERHEAD-MAC-DINH</div>")
		self.set_facility("Bệnh viện Thử N95", "/files/n95_logo.png")
		html = wf._html(frappe.get_doc(DT, self.name))
		self.assertIn("Bệnh viện Thử N95", html)
		self.assertIn("data:image/png;base64,", html)
		self.assertNotIn("LETTERHEAD-MAC-DINH", html)
		resp = self._download(wf.download_pdf, self.clin)
		self.assertIn("N95", pdf_text(resp.filecontent))

	def test_NORM95_pdf_du_noi_dung_nhu_docx(self):
		self.set_facility("Bệnh viện Thử N95", None)
		self.publish_via_flow()
		doc = frappe.get_doc(DT, self.name)
		ctx = wf.get_print_context(doc)
		text = pdf_text(self._download(wf.download_pdf, self.clin).filecontent)
		for s in (ctx["number"], "456/QĐ-BV", "05/03/2026", doc.steps[0].step_id):
			self.assertIn(s, text)
		self.assertIn("Phiên bản 1", text)

	def test_NORM95_khong_ghi_error_log(self):
		self.make_letter_head(JINJA_ERPNEXT)
		self.set_facility(None, None)
		before = frappe.db.count("Error Log")
		self._download(wf.download_pdf, self.clin)
		self.assertEqual(frappe.db.count("Error Log"), before)
		self.set_facility("Bệnh viện Thử N95", "/files/khong-co.png")
		self._download(wf.download_pdf, self.clin)
		self.assertEqual(frappe.db.count("Error Log"), before)
