"""Bỏ mã nội bộ (mã yêu cầu, giả định, tính năng) khỏi câu hiện cho người dùng (NORM-115 N15, C12).

Hàm thuần, chỉ dùng khi hiển thị: chuỗi đã lưu và chuỗi trong bộ dữ liệu vàng giữ nguyên.
"""

import re

_KIND = r"(?:FR|NFR|FEAT|BR|TBD|REF|ASM|AMD|DI|ADR|CF|DEF|NORM|TC|UC)"
_IN_PARENS = re.compile(rf"\s*\([^()]*\b{_KIND}-[^()]*\)")
_RULE = re.compile(rf"\b(Quy tắc) {_KIND}-[\w-]+")


def strip_codes(text):
	""" "Loại chi phí tạm (TBD-14)" → "Loại chi phí tạm"; "Quy tắc BR-ADJ-003: …" → "Quy tắc: …"."""
	if not text:
		return text
	return _RULE.sub(r"\1", _IN_PARENS.sub("", str(text))).strip()
