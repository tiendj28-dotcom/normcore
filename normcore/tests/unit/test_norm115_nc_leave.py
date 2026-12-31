"""N1: rời màn soạn quy trình khi còn nội dung chưa lưu thì hệ thống hỏi trước (NORM-115 T66, T70).

Chạy NcApp.vue, BsDraft.vue, load.js thật trong Node (tests/unit/js/nc_leave_harness.js), không đọc chuỗi mã nguồn.
"""

import json
import shutil
import subprocess
import unittest
from pathlib import Path

HARNESS = Path(__file__).resolve().parent / "js" / "nc_leave_harness.js"


def run_scenario(name, harness=HARNESS):
	node = shutil.which("node")
	if not node:
		raise AssertionError("Cần Node để chạy test hành vi của giao diện /nc")
	out = subprocess.run(
		[node, str(harness), name], capture_output=True, text=True, timeout=60, encoding="utf-8"
	)
	if out.returncode != 0 or not out.stdout.strip():
		raise AssertionError(out.stderr)
	result = json.loads(out.stdout.strip().splitlines()[-1])
	if "crash" in result:
		raise AssertionError(result["crash"])
	return result


class TestLeaveDraft(unittest.TestCase):
	def assert_held(self, r):
		self.assertTrue(r["loaded"])
		self.assertTrue(r["asked"])
		self.assertEqual(r["hash_while_asking"], "#bs.soan/QT-1")
		self.assertEqual(r["screen_while_asking"], "bs.soan")

	def test_chu_chua_luu_thi_hoi_va_giu_nguyen_man(self):
		r = run_scenario("text")
		self.assert_held(r)
		self.assertEqual(r["parts"], ["Chỉ định"])

	def test_o_lai_thi_giu_chu_va_lan_sau_hoi_tiep(self):
		r = run_scenario("stay")
		self.assert_held(r)
		self.assertEqual(r["kept"], "chữ mới gõ")
		self.assertTrue(r["asked_again"])
		self.assertEqual(r["screen"], "bs.soan")

	def test_roi_di_thi_sang_man_da_chon(self):
		r = run_scenario("leave")
		self.assert_held(r)
		self.assertEqual((r["hash"], r["screen"]), ("#bs.viec", "bs.viec"))
		self.assertFalse(r["still_asking"])

	def test_buoc_dang_sua_va_buoc_moi_cung_duoc_hoi(self):
		for name in ("step", "new_step"):
			with self.subTest(name):
				r = run_scenario(name)
				self.assert_held(r)
				self.assertEqual(len(r["parts"]), 1)

	def test_khong_con_gi_chua_luu_thi_di_luon(self):
		for name in ("clean", "step_open", "read_only"):
			with self.subTest(name):
				r = run_scenario(name)
				self.assertTrue(r["loaded"])
				self.assertFalse(r["asked"])
				self.assertEqual(r["screen"], "bs.viec")

	def test_dong_hoac_tai_lai_trang_cung_bi_giu(self):
		self.assertTrue(run_scenario("close")["held"])


if __name__ == "__main__":
	unittest.main()
