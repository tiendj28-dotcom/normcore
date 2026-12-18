"""NORM-113: phiên bản app và số trong PDF/DOCX quy trình (TD mục 3, tiêu chí 3, 7-10). FR-PROC-010/011, NFR-LOC-001."""

import io
import re

import frappe
from frappe.utils.change_log import get_versions

import normcore
from normcore.api import procedure_workflow as wf
from normcore.api.test_procedure_workflow import DT, WorkflowBase

DOT_ZERO = re.compile(r"^-?\d[\d.,]*\.0$")


class TestNorm113PrintNumbers(WorkflowBase):
	def setUp(self):
		self.addCleanup(frappe.db.rollback)  # setUp lỗi thì tearDown không chạy
		super().setUp()
		self._fmt = frappe.db.get_single_value("System Settings", "number_format")
		doc = frappe.get_doc(DT, self.name)
		doc.steps[0].reference_minutes = 5.0
		for title, mins in (("Bước 2", 12.0), ("Bước 3", 40.0)):
			doc.append(
				"steps",
				{"phase": "Thực hiện", "step_title": title, "description": "x", "reference_minutes": mins},
			)
		doc.save(ignore_permissions=True)
		doc.reload()
		sid = doc.steps[0].step_id
		doc.resources[0].quantity = 2.0
		doc.append(
			"resources",
			{
				"step_id": sid,
				"resource_type": "Nhân lực",
				"resource_text": "Bác sĩ",
				"quantity": 1.5,
				"uom": "phút",
				"headcount": 1,
			},
		)
		doc.append(
			"resources",
			{
				"step_id": sid,
				"resource_type": "Nhân lực",
				"resource_text": "Kỹ thuật viên",
				"quantity": 1234.5,
				"uom": "phút",
				"headcount": 1,
			},
		)
		doc.save(ignore_permissions=True)
		self.doc = frappe.get_doc(DT, self.name)

	def tearDown(self):
		frappe.db.set_single_value("System Settings", "number_format", self._fmt)
		frappe.clear_cache()
		super().tearDown()

	def test_get_versions(self):
		self.assertEqual(get_versions()["normcore"]["version"], normcore.__version__)

	def test_html_in_khong_con_so_dang_point_zero(self):
		frappe.db.set_single_value("System Settings", "number_format", "#.###,##")
		html = wf._html(self.doc)
		# FR-PROC-014 (AMD-QTKT-01): số phút in trong dòng bước "6.n. Bước n: <tên> (5 phút)"
		for s in ("(5 phút)", "(12 phút)", "(40 phút)", "<td>2</td>", "<td>1,5</td>"):
			self.assertIn(s, html)
		self.assertIsNone(re.search(r"<td>-?\d[\d.,]*\.0</td>", html))
		self.assertIsNone(re.search(r"\(-?\d[\d.,]*\.0 phút\)", html))

	def test_download_pdf(self):
		frappe.set_user(self.clin)
		try:
			wf.download_pdf(self.name)
			self.assertTrue(frappe.local.response.filecontent.startswith(b"%PDF"))
		finally:
			frappe.set_user("Administrator")

	def test_download_docx(self):
		from docx import Document

		frappe.set_user(self.clin)
		try:
			wf.download_docx(self.name)
			content = frappe.local.response.filecontent
		finally:
			frappe.set_user("Administrator")
		docx = Document(io.BytesIO(content))
		cells = [c.text for t in docx.tables for r in t.rows for c in r.cells]
		text = "\n".join(p.text for p in docx.paragraphs)
		for s in ("2", "1,5"):
			self.assertIn(s, cells)
		for s in ("(5 phút)", "(12 phút)", "(40 phút)"):  # FR-PROC-014: số phút trong dòng bước
			self.assertIn(s, text)
		self.assertEqual([c for c in cells if DOT_ZERO.match(c)], [])
		self.assertIsNone(re.search(r"\(-?\d[\d.,]*\.0 phút\)", text))

	def test_theo_cai_dat_he_thong(self):
		frappe.db.set_single_value("System Settings", "number_format", "#,###.##")
		frappe.clear_cache()
		html = wf._html(self.doc)
		self.assertIn("<td>1.5</td>", html)
		self.assertIn("<td>1,234.5</td>", html)
