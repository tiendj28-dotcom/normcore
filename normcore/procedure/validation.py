"""Điều kiện gửi duyệt quy trình (FR-PROC-008, FR-PROC-012). Thuần Python, không phụ thuộc frappe.

Đầu vào là danh sách dict có khóa như trường của DocType con. Liệt kê hết lỗi một lần, thứ tự cố định.
"""

import html
import re
import unicodedata

from normcore.procedure import ai_draft


def _blank(value):
	return value is None or not str(value).strip()


# Chỗ chờ điền của khung và của bước AI chưa ghi mô tả (NORM-116 YC-01).
_PLACEHOLDER = re.compile(r"\[\s*cần điền\s*\]", re.IGNORECASE)


def _plain(value):
	"""Chữ của ô văn bản, bỏ thẻ HTML; thẻ khối thành chỗ xuống dòng để so từng dòng với khung."""
	text = re.sub(
		r"</?(?:br|p|div|li|ul|ol|h[1-6]|table|tr|td)\b[^>]*>", "\n", str(value or ""), flags=re.IGNORECASE
	)
	text = html.unescape(re.sub(r"<[^>]*>", "", text)).replace("\xa0", " ")
	return unicodedata.normalize("NFC", text)


def _line_key(line):
	return " ".join(line.split()).rstrip(" :.").casefold()


_SKELETON_LINES = frozenset(
	_line_key(line)
	for texts in (ai_draft.SKELETON_SECTIONS, ai_draft.SKELETON_LAB_SECTIONS)
	for text in texts.values()
	for line in _plain(text).splitlines()
	if line.strip()
)


def _only_skeleton(value):
	"""Phần chỉ còn tên các mục của khung (lâm sàng hoặc xét nghiệm), chưa có chữ nào khác."""
	return all(_line_key(line) in _SKELETON_LINES for line in _plain(value).splitlines() if line.strip())


def _has_placeholder(value):
	return bool(_PLACEHOLDER.search(" ".join(_plain(value).split())))


def submit_errors(steps, resources, citations):
	"""Trả danh sách lỗi (chuỗi tiếng Việt); rỗng nghĩa là hợp lệ để gửi duyệt."""
	errors = []
	# (1) FR-PROC-012: phải có bước ở giai đoạn "Thực hiện"
	if not any(s.get("phase") == "Thực hiện" for s in steps):
		errors.append("Quy trình chưa có bước nào ở giai đoạn 'Thực hiện'")
	# (2) bước thiếu mô tả
	for s in steps:
		if _blank(s.get("description")):
			errors.append(f"Bước {s.get('step_id')} thiếu mô tả")
		if _has_placeholder(s.get("step_title")) or _has_placeholder(s.get("description")):
			errors.append(f'Bước {s.get("step_id")} ({s.get("step_title")}) còn chỗ "[Cần điền]"')
	# (3) nguồn lực thiếu số lượng, đơn vị
	for r in resources:
		qty = r.get("quantity")
		if qty is None or qty <= 0:
			errors.append(f"Dòng nguồn lực {r.get('resource_row_id')} thiếu số lượng")
		if _blank(r.get("uom")):
			errors.append(f"Dòng nguồn lực {r.get('resource_row_id')} thiếu đơn vị")
	# (4) FR-PROC-008: trích dẫn "Khác biệt" trống lý do
	for i, c in enumerate(citations, 1):
		if c.get("relation") == "Khác biệt" and _blank(c.get("deviation_reason")):
			where = c.get("target_step_id") or c.get("target_section") or "chung"
			errors.append(f"Trích dẫn dòng {i} ({where}) thuộc loại Khác biệt nhưng chưa có lý do")
	# (5) đề xuất AI chưa xử lý (UC-006 tiền điều kiện, ASM-007-11)
	for s in steps:
		if s.get("ai_suggested"):
			errors.append(f"Bước {s.get('step_id')} còn là đề xuất AI chưa xử lý")
	for r in resources:
		if r.get("ai_suggested"):
			errors.append(f"Dòng nguồn lực {r.get('resource_row_id')} còn là đề xuất AI chưa xử lý")
	return errors


def _html_blank(value):
	"""Trống = None, chỉ khoảng trắng, hoặc HTML không có chữ."""
	return not _plain(value).strip()


def _unfilled(value):
	return _only_skeleton(value) or _has_placeholder(value)


def section_errors(sections, titles):
	"""Mỗi phần văn bản bắt buộc còn trống là một lỗi, nêu tên phần như người soạn thấy trên màn hình
	(ASM-NORM115-29). Phần không áp dụng thì người soạn ghi "Không có", tính là đã điền.
	NORM-116 YC-01: phần chỉ có tên các mục của khung, hoặc còn chỗ "[Cần điền]", cũng là chưa điền."""
	errors = []
	for key, value in sections.items():
		title = titles.get(key, key)
		if _html_blank(value):
			errors.append(f'Phần {title} còn trống; không áp dụng thì ghi "Không có"')
		elif _only_skeleton(value):
			errors.append(f'Phần {title} còn trống, mới có tên các mục; không áp dụng thì ghi "Không có"')
		elif _has_placeholder(value):
			errors.append(f'Phần {title} còn chỗ "[Cần điền]"')
	return errors


def submit_warnings(sections, steps, resources, labels=None):
	"""Phần còn trống và bước chưa có nguồn lực (NORM-115 G1, G35). Bước chưa có nguồn lực chỉ là cảnh báo; phần
	trống thì `section_errors` đã chặn (ASM-NORM115-29)."""
	labels = labels or {}
	empty = [
		{"key": key, "label": labels.get(key, key)} for key, value in sections.items() if _unfilled(value)
	]
	with_resources = {r.get("step_id") for r in resources if r.get("step_id")}
	missing = [
		{"step_id": s.get("step_id"), "step_title": s.get("step_title")}
		for s in steps
		if s.get("step_id") not in with_resources
	]
	return {"empty_sections": empty, "steps_without_resources": missing}
