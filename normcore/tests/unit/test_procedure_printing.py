"""Ngữ cảnh in quy trình (FR-PROC-010; TC-PROC-07 mức đơn vị). DOCX kiểm ở tests/test_procedure_docx.py (cần python-docx)."""

import unittest
from datetime import date

from normcore.procedure.printing import print_context


def _doc(state="Nháp", **kw):
	d = {
		"name": "QT-DV1-K1-v1",
		"version_no": 1,
		"workflow_state": state,
		"service_name": "Xét nghiệm X",
		"department": "Khoa Hóa sinh",
		"overview": "<p>Đại cương mẫu</p>",
		"steps": [
			{
				"step_id": "S001",
				"phase": "Thực hiện",
				"step_title": "Lấy mẫu",
				"description": "Mô tả A",
				"reference_minutes": 5,
			},
		],
		"resources": [{"step_id": "S001", "resource_text": "Găng tay", "quantity": 2, "uom": "đôi"}],
	}
	d.update(kw)
	return d


SIGS = {
	"drafter": {"user": "a@x", "date": date(2026, 1, 2)},
	"director": {"user": "d@x", "date": date(2026, 1, 9)},
}


class TestPrinting(unittest.TestCase):
	def test_TC_PROC_07_ban_nhap_co_du_thao(self):
		ctx = print_context(_doc(), {}, date(2026, 2, 1))
		self.assertTrue(ctx["is_draft"])
		self.assertEqual(ctx["watermark"], "DỰ THẢO")

	def test_TC_PROC_07_ban_ban_hanh(self):
		ctx = print_context(_doc("Đã ban hành", decision_no="123/QĐ-BV", effective_date="2026-03-05"), SIGS)
		self.assertFalse(ctx["is_draft"])
		self.assertEqual(ctx["watermark"], "")
		self.assertEqual(ctx["decision_no"], "123/QĐ-BV")
		self.assertEqual(ctx["version"], "Phiên bản 1")
		self.assertEqual(ctx["effective_date"], "05/03/2026")
		self.assertEqual(
			[s["label"] for s in ctx["signatures"]],
			["Người soạn", "Trưởng khoa", "Hội đồng chuyên môn", "Giám đốc"],
		)
		self.assertEqual(ctx["signatures"][3]["date"], "09/01/2026")

	def test_da_thay_the_khong_du_thao_co_ghi_chu(self):
		ctx = print_context(_doc("Đã thay thế"), {})
		self.assertFalse(ctx["is_draft"])
		self.assertEqual(ctx["status_note"], "Đã thay thế")

	def test_tam_phan_va_buoc_nhom_theo_giai_doan(self):
		ctx = print_context(_doc(), {})
		self.assertEqual(len(ctx["sections"]), 8)
		self.assertEqual([p["phase"] for p in ctx["phases"]], ["Thực hiện"])
		self.assertEqual(ctx["phases"][0]["steps"][0]["resources"][0]["uom"], "đôi")


class TestPrintingMoH(unittest.TestCase):
	"""TC-PROC-10, FR-PROC-014 (AMD-QTKT-01): đánh số như văn bản Hướng dẫn QTKT của Bộ Y tế."""

	def test_TC_PROC_10_phan_1_7_va_buoc_6_n(self):
		steps = [
			{
				"step_id": "S003",
				"phase": "Chuẩn bị",
				"step_title": "Vô cảm",
				"description": "Gây tê tại chỗ.",
			},
			{
				"step_id": "S001",
				"phase": "Thực hiện",
				"step_title": "Chọc kim",
				"description": "Dòng 1\nDòng <2>",
			},
			{
				"step_id": "S002",
				"phase": "Kết thúc",
				"step_title": "Kết thúc quy trình",
				"description": "Bàn giao.",
			},
		]
		ctx = print_context(_doc(steps=steps, resources=[]), {})
		self.assertEqual(
			[s["title"] for s in ctx["sections"]],
			[
				"1. ĐẠI CƯƠNG",
				"2. CHỈ ĐỊNH",
				"3. CHỐNG CHỈ ĐỊNH",
				"4. THẬN TRỌNG",
				"5. CHUẨN BỊ",
				"6. TIẾN HÀNH QUY TRÌNH KỸ THUẬT",
				"7. THEO DÕI VÀ XỬ TRÍ TAI BIẾN",
				"TÀI LIỆU THAM KHẢO",
			],
		)
		self.assertEqual(
			[s["label"] for s in ctx["steps"]],
			["6.1. Bước 1: Vô cảm", "6.2. Bước 2: Chọc kim", "6.3. Bước 3: Kết thúc quy trình"],
		)
		self.assertEqual(ctx["steps"][1]["description_html"], "Dòng 1<br>Dòng &lt;2&gt;")
		self.assertEqual([p["phase"] for p in ctx["phases"]], ["Chuẩn bị", "Thực hiện", "Kết thúc"])


class TestPrintingPlainText(unittest.TestCase):
	def test_chu_thuan_giu_xuong_dong_html_cu_giu_nguyen(self):
		from normcore.procedure.printing import text_html

		self.assertEqual(text_html("Dòng 1\n- Dòng <2>"), "Dòng 1<br>- Dòng &lt;2&gt;")
		self.assertEqual(text_html("<p>Cũ</p>"), "<p>Cũ</p>")
		self.assertEqual(text_html(None), "")
		ctx = print_context(_doc(overview="A\nB"), {})
		self.assertEqual(ctx["sections"][0]["html"], "A<br>B")


class TestPrintingLabLayout(unittest.TestCase):
	def test_mau_xet_nghiem_in_theo_de_cuong_xet_nghiem(self):
		doc = _doc(overview="A", cautions="ATSH", monitoring="Sai sót")
		doc["qtkt_layout"] = "Xét nghiệm"
		ctx = print_context(doc, {})
		self.assertEqual(
			[s["title"] for s in ctx["sections"]],
			[
				"1. ĐẠI CƯƠNG",
				"2. CHUẨN BỊ",
				"3. AN TOÀN",
				"4. CÁC BƯỚC TIẾN HÀNH",
				"5. NHỮNG SAI SÓT VÀ XỬ TRÍ",
				"TÀI LIỆU THAM KHẢO",
			],
		)
		self.assertEqual(ctx["sections"][2]["text"], "ATSH")
		if ctx["steps"]:
			self.assertTrue(ctx["steps"][0]["label"].startswith("4.1. Bước 1"))
