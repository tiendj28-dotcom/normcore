"""NORM-94 YC-04: nhúng ảnh nội bộ vào HTML trước khi dựng PDF, để wkhtmltopdf không gọi mạng (host_name sai).
Hàm thuần: `resolve(url)` do nơi gọi cung cấp, trả (mime, bytes) hoặc None (không đọc được)."""

import base64
import re

# GIF trong suốt 1x1: thay cho ảnh không nhúng được (thẻ img thiếu src làm hỏng bước xử lý ảnh của Frappe)
BLANK = "data:image/gif;base64,R0lGODlhAQABAAAAACw="
SRC_ATTR = re.compile(r"""(\s)src\s*=\s*(["'])(.*?)\2""", re.I | re.S)
CSS_URL = re.compile(r"""url\(\s*(["']?)(.*?)\1\s*\)""", re.I | re.S)


def _data_uri(found):
	mime, content = found
	return f"data:{mime};base64,{base64.b64encode(content).decode('ascii')}"


def inline_assets(html: str, resolve, on_missing=None) -> str:
	"""Thay `src="..."` và `url(...)` bằng data URI. data: giữ nguyên. Không đọc được hoặc URL ngoài thì thay ảnh trong suốt / `none`
	(không để wkhtmltopdf gọi mạng) và báo `on_missing(url)` một lần cho mỗi URL."""
	seen = set()

	def lookup(url):
		url = url.strip()
		if url.startswith("data:") or not url:
			return url
		found = resolve(url)
		if not found:
			if on_missing and url not in seen:
				seen.add(url)
				on_missing(url)
			return None
		return _data_uri(found)

	def src(m):
		new = lookup(m.group(3))
		if new is None:
			new = BLANK
		return m.group(0) if new == m.group(3).strip() else f"{m.group(1)}src={m.group(2)}{new}{m.group(2)}"

	def css(m):
		new = lookup(m.group(2))
		if new is None:
			return "none"
		return m.group(0) if new == m.group(2).strip() else f"url({m.group(1)}{new}{m.group(1)})"

	return CSS_URL.sub(css, SRC_ATTR.sub(src, html or ""))
