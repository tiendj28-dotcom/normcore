"""NORM-94 YC-01: nút Khởi tạo bộ định mức trên form dịch vụ có bản dịch, đăng ký hook, không mã màu."""

import csv
import json
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
JS = ROOT / "public" / "js" / "technical_service_norm.js"
I18N = re.compile(r"__\(\s*(\"(?:[^\"\\]|\\.)*\"|'(?:[^'\\]|\\.)*')")


class TestServiceNormButton(unittest.TestCase):
	def test_chuoi_co_ban_dich(self):
		vi = {
			r[0]: r[1]
			for r in csv.reader(open(ROOT / "translations" / "vi.csv", encoding="utf-8"))
			if len(r) > 1
		}
		used = {m[1:-1] for m in I18N.findall(JS.read_text(encoding="utf-8"))}
		self.assertIn("Create norm set", used)
		self.assertEqual(sorted(used - set(vi)), [])
		self.assertEqual(vi["Create norm set"], "Khởi tạo bộ định mức")

	def test_dang_ky_qua_hook_registry(self):
		reg = json.loads((ROOT / "hook_registry" / "NORM-94.json").read_text(encoding="utf-8"))
		self.assertIn("/assets/normcore/js/technical_service_norm.js", reg["app_include_js"])

	def test_goi_dung_api_va_norm_create(self):
		src = JS.read_text(encoding="utf-8")
		self.assertIn("normcore.api.norm_sources.service_norm_sources", src)
		self.assertIn("normcore.norm.create", src)
		self.assertIsNone(re.search(r"#[0-9a-fA-F]{3,8}\b|rgba?\(", src))
