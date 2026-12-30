"""NORM-115 T61 (AMD-NORM115-05): /nc không còn chỗ nào dẫn sang giao diện Frappe."""

import re
import unittest
from pathlib import Path

APP = Path(__file__).resolve().parents[2]
NC = APP / "public" / "js" / "nc_app"
BANNED = re.compile(r"trang quản trị|deskUrl|deskBase|deskLinks|desk_base|[\"'`(]/(app|desk)(/|[\"'`])", re.I)


class TestKhongConDesk(unittest.TestCase):
	def test_nc_app_khong_lien_ket_desk(self):
		files = [*NC.rglob("*.vue"), *NC.rglob("*.js")]
		self.assertGreater(len(files), 50)
		for f in [*files, APP / "www" / "nc.html", APP / "www" / "nc.py", APP / "api" / "nc_portal.py"]:
			found = BANNED.findall(f.read_text(encoding="utf-8"))
			self.assertEqual(found, [], f.name)

	def test_moi_man_trong_menu_co_thanh_phan(self):
		from normcore.core.nc_personas import PERSONAS

		index = (NC / "views" / "index.js").read_text(encoding="utf-8")
		for p in PERSONAS:
			keys = [n[0] for n in p["nav"]] + [k for ks in p.get("subnav", {}).values() for k in ks]
			for key in keys:
				self.assertIn(f'"{key}":', index, key)
