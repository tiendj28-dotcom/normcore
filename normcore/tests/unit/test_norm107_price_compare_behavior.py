"""NORM-107: Bàn so sánh giá không báo lỗi giả khi frappe.call trả về jQuery Deferred (không có .finally).

Chạy khối <script> thật của PriceCompare.vue trong Node (tests/unit/js/price_compare_harness.js).
"""

import json
import shutil
import subprocess
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
VUE = ROOT / "public" / "js" / "price_compare" / "PriceCompare.vue"
HARNESS = Path(__file__).resolve().parent / "js" / "price_compare_harness.js"


def run_scenario(name):
	node = shutil.which("node")
	if not node:
		raise AssertionError("Cần Node để chạy test hành vi của Bàn so sánh giá")
	out = subprocess.run([node, str(HARNESS), str(VUE), name], capture_output=True, text=True, timeout=60)
	if out.returncode != 0:
		raise AssertionError(out.stderr)
	result = json.loads(out.stdout.strip().splitlines()[-1])
	if "crash" in result:
		raise AssertionError(result)
	return result


class TestPriceCompareDeferred(unittest.TestCase):
	def test_NORM107_mo_co_kich_ban_khong_hop_loi(self):
		r = run_scenario("open_with_scenario")
		self.assertEqual(r["error"], "")
		self.assertIs(r["scenarioLoading"], False)
		self.assertEqual(r["scenario"]["name"], "TG-2026-019")
		self.assertEqual(r["consoleErrors"], [])

	def test_NORM107_mo_khong_kich_ban_khong_hop_loi(self):
		r = run_scenario("open_no_scenario")
		self.assertEqual(r["error"], "")
		self.assertIs(r["scenarioLoading"], False)
		self.assertIsNone(r["scenario"])
		self.assertEqual(r["consoleErrors"], [])

	def test_NORM107_loi_api_kich_ban_khong_hien_hop_loi(self):
		r = run_scenario("scenario_api_error")
		self.assertEqual(r["error"], "")
		self.assertIs(r["scenarioLoading"], False)
		self.assertIsNone(r["scenario"])
		self.assertEqual(r["consoleErrors"], [])

	def test_NORM107_loi_so_sanh_van_bao_loi(self):
		r = run_scenario("comparison_error")
		self.assertEqual(r["error"], "Lỗi máy chủ")
		self.assertEqual(r["consoleErrors"], [])

	def test_NORM107_khong_tham_so_run(self):
		r = run_scenario("no_run")
		self.assertEqual(r["error"], "")
		self.assertNotIn("get_comparison", r["calls"])
		self.assertEqual(r["consoleErrors"], [])

	def test_NORM107_kich_ban_moi(self):
		r = run_scenario("new_scenario")
		self.assertIn("create_scenario", r["calls"])
		self.assertIs(r["showScenario"], True)
		self.assertIs(r["scenarioLoading"], False)
		self.assertEqual(r["msgprints"], [])
		self.assertEqual(r["consoleErrors"], [])

	def test_NORM107_giu_dong_dang_chon(self):
		r = run_scenario("keep_selected")
		self.assertEqual(r["detailCalls"], ["SC-1"])
		self.assertEqual(r["error"], "")
