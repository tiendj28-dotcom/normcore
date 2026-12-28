"""NORM-114 — canh "không ghi đè" (TD mục 3 tiêu chí 4, 5, 11; AMD-NORM114-01). Không cần site."""

import fnmatch
import os
import re
import subprocess
import unittest

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", ".."))
APP = os.path.join(ROOT, "normcore")
NC_APP = os.path.join(APP, "public", "js", "nc_app")

ALLOWED = [
	"docs/features/NORM-114/*",
	"docs/decisions/*",
	"docs/architecture.md",
	"docs/design.md",
	"docs/ux-foundations.md",
	"docs/rtm.md",
	"docs/verification-report.md",
	"docs/as-built/NORM-114.md",
	"normcore/www/nc.*",
	"normcore/public/js/nc_app/*",
	"normcore/api/nc_portal.py",
	"normcore/core/nc_personas.py",
	"normcore/translations/vi.d/NORM-114.csv",
	"normcore/tests/test_norm114_*.py",
	"normcore/tests/unit/test_norm114_*.py",
]


def git(*args):
	return subprocess.run(["git", *args], cwd=ROOT, capture_output=True, text=True, check=True).stdout


def merge_base():
	"""Gốc nhánh so với origin/develop; None nếu bản checkout không có (job site của CI cài app từ bản clone cục bộ
	không có remote develop và không có lịch sử). Việc kiểm thật chạy ở job "Tài liệu, golden, unit test" (fetch-depth 0)."""
	for _ in range(2):
		try:
			return git("merge-base", "HEAD", "origin/develop").strip()
		except subprocess.CalledProcessError:
			fetch = subprocess.run(
				["git", "fetch", "--no-tags", "origin", "develop:refs/remotes/origin/develop"],
				cwd=ROOT,
				capture_output=True,
			)
			if fetch.returncode:
				return None
	return None


class TestNoOverride(unittest.TestCase):
	def test_chi_them_tep_trong_pham_vi(self):
		base = merge_base()
		if base is None:
			self.skipTest("Không có origin/develop trong bản checkout này (job site của CI); kiểm ở job unit")
		changed = [f for f in git("diff", "--name-only", base).splitlines() if f]
		bad = [f for f in changed if not any(fnmatch.fnmatch(f, pat) for pat in ALLOWED)]
		self.assertEqual(bad, [], "tệp ngoài phạm vi NORM-114 (không ghi đè Desk)")

	def test_hooks_khong_nap_nc_app(self):
		with open(os.path.join(APP, "hooks.py"), encoding="utf-8") as f:
			text = f.read()
		for line in text.splitlines():
			if re.match(r"\s*(app_include_|web_include_)", line):
				self.assertNotIn("nc_app", line)
		self.assertNotIn("nc_app", text)

	def test_css_moi_bo_chon_duoi_nc_app(self):
		with open(os.path.join(NC_APP, "nc_app.bundle.css"), encoding="utf-8") as f:
			css = re.sub(r"/\*.*?\*/", "", f.read(), flags=re.S)
		bad = []

		def walk(text):
			i = 0
			while i < len(text):
				k = text.find("{", i)
				if k < 0:
					break
				head = text[i:k].strip()
				d, j = 0, k
				while True:
					d += text[j] == "{"
					d -= text[j] == "}"
					if d == 0:
						break
					j += 1
				if head.startswith("@media") or head.startswith("@supports"):
					walk(text[k + 1 : j])
				elif not head.startswith("@"):
					for sel in head.split(","):
						sel = sel.strip()
						if not (sel.startswith("#nc-app") or sel.startswith("body.nc")):
							bad.append(sel)
				i = j + 1

		walk(css)
		self.assertEqual(bad, [])

	def test_khong_tinh_gia_o_client(self):
		pat = re.compile(r"\b(GIO|TIEN_MAY|K_A|GLU_A\w*)\b")
		hits = []
		for d, _, files in os.walk(NC_APP):
			for fn in files:
				if fn.endswith((".js", ".vue", ".css")):
					p = os.path.join(d, fn)
					with open(p, encoding="utf-8") as f:
						if pat.search(f.read()):
							hits.append(p)
		self.assertEqual(hits, [])
