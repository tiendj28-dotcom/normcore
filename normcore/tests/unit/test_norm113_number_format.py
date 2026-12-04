"""NORM-113: định dạng số trong ngữ cảnh in quy trình (TD 2.2; tiêu chí 4, 5, 6). NFR-LOC-001."""

import pytest

from normcore.procedure import printing as p

US = (".", ",")


@pytest.mark.parametrize(
	("value", "seps", "expected"),
	[
		(5.0, p.DEFAULT_SEPARATORS, "5"),
		(12.0, p.DEFAULT_SEPARATORS, "12"),
		(40.0, p.DEFAULT_SEPARATORS, "40"),
		(0, p.DEFAULT_SEPARATORS, "0"),
		(0.0, p.DEFAULT_SEPARATORS, "0"),
		(None, p.DEFAULT_SEPARATORS, ""),
		("", p.DEFAULT_SEPARATORS, ""),
		(2.5, p.DEFAULT_SEPARATORS, "2,5"),
		(0.125, p.DEFAULT_SEPARATORS, "0,125"),
		(1.0004, p.DEFAULT_SEPARATORS, "1"),
		(1.2345, p.DEFAULT_SEPARATORS, "1,235"),
		(1234.5, p.DEFAULT_SEPARATORS, "1.234,5"),
		(1234567, p.DEFAULT_SEPARATORS, "1.234.567"),
		(1234.5, US, "1,234.5"),
		(-3.0, p.DEFAULT_SEPARATORS, "-3"),
		("abc", p.DEFAULT_SEPARATORS, "abc"),
	],
)
def test_format_number(value, seps, expected):
	assert p.format_number(value, seps) == expected


def test_separators():
	assert p.separators("", ".") == (",", ".")
	assert p.separators("", ",") == (".", ",")
	assert p.separators(",", ".") == (",", ".")
	assert p.separators(".", ",") == (".", ",")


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


def test_print_context_minutes_text_quantity_text():
	doc = _doc()
	ctx = p.print_context(doc, {})
	mins = [s["minutes_text"] for ph in ctx["phases"] for s in ph["steps"]]
	assert mins == ["5", "12", "40"]
	res = [r["quantity_text"] for ph in ctx["phases"] for s in ph["steps"] for r in s["resources"]]
	assert res == ["2", "1,5"]
	assert [r["quantity_text"] for r in ctx["resources"]] == ["2", "1,5"]
	assert all("quantity_text" not in r for r in doc["resources"])


def test_print_context_theo_number_seps():
	ctx = p.print_context(_doc(), {}, number_seps=US)
	assert ctx["resources"][1]["quantity_text"] == "1.5"
