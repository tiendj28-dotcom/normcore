"""NORM-115 T09 (TD 4.7; G26, T8, C13): khởi động /nc."""

import unittest

from normcore.core import nc_personas as p

T8_SCREENS = {
	"tc.dv.kt", "tc.dv.sl", "tc.dv.cls", "tc.tg.thieu", "tc.tg.gt",
	"tc.tg.dn", "tc.gia.tc", "tc.gia.pa", "tc.gia.xh", "tc.ds.vc",
}  # fmt: skip


class TestDeskBase(unittest.TestCase):
	def test_v15_app(self):
		self.assertEqual(p.desk_base(15), "/app")

	def test_v16_desk(self):
		self.assertEqual(p.desk_base(16), "/desk")

	def test_override_thang(self):
		self.assertEqual(p.desk_base(16, "/x"), "/x")
		self.assertEqual(p.desk_base(15, "/x"), "/x")

	def test_override_rong_bi_bo_qua(self):
		self.assertEqual(p.desk_base(16, ""), "/desk")


class TestSubnavTc(unittest.TestCase):
	def setUp(self):
		self.tc = next(x for x in p.PERSONAS if x["key"] == "tc")

	def test_subnav_chua_du_muoi_man_hinh_T8(self):
		in_sub = {k for ks in self.tc["subnav"].values() for k in ks}
		self.assertTrue(T8_SCREENS <= in_sub)

	def test_nav_giu_nguyen(self):
		self.assertEqual(len(self.tc["nav"]), 6)

	def test_moi_man_hinh_subnav_la_ma_hop_le(self):
		for ks in self.tc["subnav"].values():
			for k in ks:
				self.assertRegex(k, r"^[a-z]{2}(\.[a-z]+)+$")


class TestPersonaCards(unittest.TestCase):
	def test_moi_vai_mot_the(self):
		cards = p.persona_cards(p.PERSONAS)
		self.assertEqual([c["key"] for c in cards], [x["key"] for x in p.PERSONAS])
		self.assertEqual(len({c["label"] for c in cards}), len(cards))
