"""NORM-107: chặn tái phạm `.finally(` đặt sau frappe.call chưa bọc Promise.resolve (jQuery Deferred không có finally)."""

import re
import unittest
from pathlib import Path

JS_DIR = Path(__file__).resolve().parents[2] / "public" / "js"
CALL = re.compile(r"frappe\s*\.call\(")


class TestNoDeferredFinally(unittest.TestCase):
	def test_NORM107_khong_finally_tren_deferred(self):
		violations = []
		for path in sorted([*JS_DIR.rglob("*.vue"), *JS_DIR.rglob("*.js")]):
			text = path.read_text(encoding="utf-8")
			if ".finally(" not in text:
				continue
			for m in CALL.finditer(text):
				if "Promise.resolve(" not in text[max(0, m.start() - 40) : m.start()]:
					violations.append(f"{path.relative_to(JS_DIR)}:{text.count(chr(10), 0, m.start()) + 1}")
		self.assertEqual(violations, [])
