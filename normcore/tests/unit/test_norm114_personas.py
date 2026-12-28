"""NORM-114 — vai trên /nc ↔ vai trò NC (ASM-NORM114-02, -03). Hàm thuần, không cần site."""

import unittest

from normcore.core import nc_personas as p


def keys(roles, admin=False):
	return [x["key"] for x in p.personas_for(roles, admin)]


class TestPersonas(unittest.TestCase):
	def test_co_12_vai(self):
		self.assertEqual(len(p.PERSONAS), 12)

	def test_clinician(self):
		self.assertEqual(keys(["NC Clinician"]), ["bs", "dd", "xn"])

	def test_department_head(self):
		self.assertEqual(keys(["NC Department Head"]), ["bs", "dd", "tk", "xn"])

	def test_finance(self):
		self.assertEqual(keys(["NC Finance"]), ["tc"])

	def test_auditor(self):
		self.assertEqual(keys(["NC Auditor"]), ["ks"])

	def test_consultant(self):
		self.assertEqual(keys(["NC Consultant"]), ["dd", "tv"])

	def test_quan_tri_thay_ca_12(self):
		self.assertEqual(len(keys([], admin=True)), 12)

	def test_khong_vai_nc(self):
		self.assertEqual(keys(["Guest", "All"]), [])

	def test_moi_vai_co_man_hinh_dau_trong_menu(self):
		for x in p.PERSONAS:
			self.assertIn(x["home"], [n[0] for n in x["nav"]])

	def test_read_only(self):
		self.assertTrue(p.is_read_only(["NC Auditor", "Guest"]))
		self.assertFalse(p.is_read_only(["NC Auditor", "NC Finance"]))
		self.assertFalse(p.is_read_only([]))
