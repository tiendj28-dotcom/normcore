"""NORM-114 (review PR #122, ASM-NORM114-15): mọi hàm ghi của ui_seed từ chối chạy trên site không có đuôi `.test`."""

from unittest.mock import patch

import frappe
from frappe.tests.utils import FrappeTestCase

from normcore.tests import ui_seed

HAM_GHI = (
	"run",
	"submit_proposal",
	"seed_time_studies",
	"assign_departments",
	"seed_norm_sets",
	"seed_below_cost_proposal",
	"set_council_secretary",
	"seed_qc_plan",
)


class TestSeedGuard(FrappeTestCase):
	def test_tu_choi_site_khong_phai_test(self):
		for name in HAM_GHI:
			args = ("PAG-X",) if name == "submit_proposal" else ()
			with patch.object(frappe.local, "site", "staging.example.com"):
				with self.assertRaises(RuntimeError, msg=name):
					getattr(ui_seed, name)(*args)

	def test_guard_cho_phep_site_test(self):
		with patch.object(frappe.local, "site", "normcore-ui.test"):
			ui_seed._guard()
