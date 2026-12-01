"""NORM-94 YC-04: inline_assets (hàm thuần)."""

import base64
import unittest

from normcore.procedure.assets import inline_assets

PNG = b"\x89PNG-demo"
B64 = base64.b64encode(PNG).decode()


def resolve(url):
	return ("image/png", PNG) if url in ("/files/logo.png", "/assets/normcore/x.png") else None


class TestInlineAssets(unittest.TestCase):
	def test_nhung_src_noi_bo(self):
		out = inline_assets('<img src="/files/logo.png"><img src=\'/assets/normcore/x.png\'>', resolve)
		self.assertEqual(out.count(f"data:image/png;base64,{B64}"), 2)
		self.assertNotIn("/files/", out)
		self.assertNotIn("/assets/", out)

	def test_url_trong_style(self):
		out = inline_assets('<div style="background:url(/files/logo.png)">', resolve)
		self.assertIn(f"url(data:image/png;base64,{B64})", out)

	def test_khong_doc_duoc_hoac_ngoai_thi_bo_va_bao_mot_lan(self):
		missing = []
		html = '<img src="http://cdn.example/a.png"><img src="/files/nope.png"><img src="/files/nope.png">'
		out = inline_assets(html, resolve, missing.append)
		self.assertEqual(out.count("data:image/gif;base64,"), 3)
		self.assertNotIn("http", out)
		self.assertNotIn("/files/", out)
		self.assertEqual(sorted(missing), ["/files/nope.png", "http://cdn.example/a.png"])

	def test_data_uri_giu_nguyen_va_html_khac_khong_doi(self):
		html = '<p>Xin chào</p><img src="data:image/gif;base64,AAA">'
		self.assertEqual(inline_assets(html, resolve), html)
		self.assertEqual(inline_assets("", resolve), "")
