"""NORM-113: định dạng số trong ngữ cảnh in quy trình (TD 2.2; tiêu chí 4, 5, 6). NFR-LOC-001."""

import unittest

from normcore.procedure import printing as p

US = (".", ",")
VN = p.DEFAULT_SEPARATORS

CASES = [
	(5.0, VN, "5"),
	(12.0, VN, "12"),
	(40.0, VN, "40"),
	(0, VN, "0"),
	(0.0, VN, "0"),
	(None, VN, ""),
	("", VN, ""),
	(2.5, VN, "2,5"),
	(0.125, VN, "0,125"),
	(1.0004, VN, "1"),
	(1.2345, VN, "1,235"),
	(1234.5, VN, "1.234,5"),
	(1234567, VN, "1.234.567"),
	(1234.5, US, "1,234.5"),
	(-3.0, VN, "-3"),
	("abc", VN, "abc"),
]


def _doc():
	return {
		"steps": [
			{"step_id": "B1", "phase": "Thực hiện", "reference_minutes": 5.0},
			{"step_id": "B2", "phase": "Thực hiện", "reference_minutes": 12.0},
			{"step_id": "B3", "phase": "Kết thúc", "reference_minutes": 40.0},
		],
		"resources": [
			{"step_id": "B1", "quantity": 2.0},
			{"step_id": "B2", "quantity": 1.5},
		],
	}


class TestNorm113NumberFormat(unittest.TestCase):
	def test_format_number(self):
		for value, seps, expected in CASES:
			with self.subTest(value=value, seps=seps):
				self.assertEqual(p.format_number(value, seps), expected)

	def test_separators(self):
		self.assertEqual(p.separators("", "."), (",", "."))
		self.assertEqual(p.separators("", ","), (".", ","))
		self.assertEqual(p.separators(",", "."), (",", "."))
		self.assertEqual(p.separators(".", ","), (".", ","))

	def test_print_context_minutes_text_quantity_text(self):
		doc = _doc()
		ctx = p.print_context(doc, {})
		mins = [s["minutes_text"] for ph in ctx["phases"] for s in ph["steps"]]
		self.assertEqual(mins, ["5", "12", "40"])
		res = [r["quantity_text"] for ph in ctx["phases"] for s in ph["steps"] for r in s["resources"]]
		self.assertEqual(res, ["2", "1,5"])
		self.assertEqual([r["quantity_text"] for r in ctx["resources"]], ["2", "1,5"])
		self.assertTrue(all("quantity_text" not in r for r in doc["resources"]))

	def test_print_context_theo_number_seps(self):
		ctx = p.print_context(_doc(), {}, number_seps=US)
		self.assertEqual(ctx["resources"][1]["quantity_text"], "1.5")
