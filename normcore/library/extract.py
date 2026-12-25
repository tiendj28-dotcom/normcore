"""Tách văn bản theo trang từ PDF/DOCX (FR-LIB-003, FR-LIB-004, FR-LIB-005). Không import frappe.

`pypdf` và `python-docx` import bên trong hàm để các module thuần khác chạy được không cần gói ngoài.
"""

import io
import os
import re
import shutil
import subprocess
import tempfile
import unicodedata
from collections import Counter
from dataclasses import dataclass

OCR_CHARS_PER_PAGE = 20  # ASM-020-05


class ExtractionError(Exception):
	"""Thông điệp tiếng Việt, dùng làm `index_error`."""


@dataclass
class Page:
	number: int | None
	text: str


def file_kind(filename):
	name = (filename or "").lower()
	if name.endswith(".pdf"):
		return "pdf"
	if name.endswith(".docx"):
		return "docx"
	raise ExtractionError("Chỉ nhận tệp PDF hoặc DOCX")


def needs_ocr(pages):
	"""PDF mà tổng ký tự chữ < 20 ký tự mỗi trang."""
	if not pages:
		return True
	chars = sum(len("".join(p.text.split())) for p in pages)
	return chars < OCR_CHARS_PER_PAGE * len(pages)


_WORD = re.compile(r"[^\W\d_]+")
_SPLIT_WORD = re.compile(r"(?<![^\W_])([^\W\d_]{1,4}) ([^\W\d_]{1,4})(?![^\W_])")
_TONES = frozenset("\u0300\u0301\u0303\u0309\u0323")
_VOWELS = frozenset("aeiouy")
_UNITS = frozenset({"m", "g", "l", "h", "u"})
_VOCAB_MIN = 3


def _plain(word):
	return unicodedata.normalize("NFD", word.lower())


def _has_tone(word):
	return any(c in _TONES for c in _plain(word))


def join_split_words(pages):
	"""Bỏ dấu cách thừa giữa một âm tiết do phông PDF ("ph ẫu thu ật" -> "phẫu thuật"). Không đổi chữ nào.

	Chỉ nối khi phần sau bắt đầu bằng nguyên âm, phần trước không mang dấu thanh, và từ ghép lại xuất hiện
	nguyên vẹn ở chỗ khác trong chính văn bản đó.
	"""
	vocab = Counter(w.lower() for p in pages for w in _WORD.findall(p.text))

	def join(m):
		a, b = m.groups()
		# phông PDF chỉ tách trước chữ có dấu, nên phần sau phải có chữ có dấu
		if b.isascii() or _has_tone(a) or _plain(b)[0] not in _VOWELS:
			return m.group(0)
		if vocab[(a + b).lower()] < _VOCAB_MIN:
			return m.group(0)
		if a.isupper() != b.isupper() and not (len(a) == 1 and a.islower()) and not a.istitle():
			return m.group(0)
		if len(a) == 1 and a.isupper() and b.islower():  # "nhóm B ức"
			return m.group(0)
		if a.lower() in _UNITS and re.search(r"\d\s*$", m.string[: m.start()][-6:]):  # "5 m ở"
			return m.group(0)
		if any(c in _VOWELS for c in _plain(a)) and not _has_tone(b):  # "cho ăn", "lo âu": hai từ thật
			return m.group(0)
		return a + b

	return [Page(p.number, _SPLIT_WORD.sub(join, p.text)) for p in pages]


def _pdf_pages(content):
	from pypdf import PdfReader

	try:
		reader = PdfReader(io.BytesIO(content))
		if reader.is_encrypted:
			raise ExtractionError("Không đọc được tệp: tệp PDF được mã hóa")
		pages = [Page(i + 1, (p.extract_text() or "").replace("\t", " ")) for i, p in enumerate(reader.pages)]
	except ExtractionError:
		raise
	except Exception as e:
		raise ExtractionError(f"Không đọc được tệp: {str(e)[:120] or type(e).__name__}") from e
	if not pages:
		raise ExtractionError("Không đọc được tệp: tệp PDF không có trang nào")
	return join_split_words(pages)


def _docx_pages(content):
	try:
		from docx import Document
		from docx.table import Table
		from docx.text.paragraph import Paragraph

		doc = Document(io.BytesIO(content))
		lines = []
		# Theo đúng thứ tự trong tệp: bảng ở quy trình nào thì nằm trong quy trình đó
		for el in doc.element.body.iterchildren():
			if el.tag.endswith("}p"):
				lines.append(Paragraph(el, doc).text)
			elif el.tag.endswith("}tbl"):
				for row in Table(el, doc).rows:
					cells = []
					for c in row.cells:  # ô gộp ngang được python-docx trả lại nhiều lần
						if not cells or cells[-1]._tc is not c._tc:
							cells.append(c)
					lines.append(" | ".join(c.text for c in cells))
	except Exception as e:
		raise ExtractionError(f"Không đọc được tệp: {str(e)[:120] or type(e).__name__}") from e
	return [Page(None, "\n".join(lines))]


def extract_pages(content, filename, ocr=None):
	kind = file_kind(filename)
	if kind == "docx":
		return _docx_pages(content)
	pages = _pdf_pages(content)
	if not needs_ocr(pages):
		return pages
	if ocr is None:
		raise ExtractionError("Tệp PDF không có lớp văn bản và máy chủ chưa có bộ nhận dạng ký tự")
	try:
		result = ocr(content)
	except Exception as e:
		raise ExtractionError(f"Nhận dạng ký tự thất bại: {str(e)[:120] or type(e).__name__}") from e
	if not result or needs_ocr(result):
		raise ExtractionError("Nhận dạng ký tự thất bại: không nhận được chữ nào")
	return result


def tesseract_ocr(content, timeout=600):
	"""Bộ mặc định: pdftoppm -r 300 rồi tesseract -l vie, từng trang."""
	with tempfile.TemporaryDirectory() as tmp:
		pdf = os.path.join(tmp, "in.pdf")
		with open(pdf, "wb") as f:
			f.write(content)
		subprocess.run(
			["pdftoppm", "-r", "300", "-png", pdf, os.path.join(tmp, "p")],
			check=True,
			timeout=timeout,
			capture_output=True,
		)
		images = sorted(n for n in os.listdir(tmp) if n.startswith("p") and n.endswith(".png"))
		pages = []
		for i, name in enumerate(images):
			out = subprocess.run(
				["tesseract", os.path.join(tmp, name), "-", "-l", "vie"],
				check=True,
				timeout=timeout,
				capture_output=True,
			)
			pages.append(Page(i + 1, out.stdout.decode("utf-8", "replace")))
		return pages


def available_ocr():
	if shutil.which("tesseract") and shutil.which("pdftoppm"):
		return tesseract_ocr
	return None
