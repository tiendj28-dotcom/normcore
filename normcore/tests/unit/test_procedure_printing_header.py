"""Header PDF quy trình (NORM-95, FR-PROC-010): phát hiện mã Jinja và dựng header đơn vị."""

import pytest

from normcore.procedure import printing


@pytest.mark.parametrize("s", ["{% set a = 1 %}", "x {{ doc.company }}", "{# ghi chú #}"])
def test_has_template_code_co_ma(s):
	assert printing.has_template_code(s) is True


@pytest.mark.parametrize("s", ["", None, "<b>Bệnh viện</b>", "{ một ngoặc }"])
def test_has_template_code_khong_ma(s):
	assert printing.has_template_code(s) is False


def test_facility_header_trong():
	assert printing.facility_header(None, None) == ""
	assert printing.facility_header("", "  ") == ""


def test_facility_header_escape_ten():
	h = printing.facility_header("<script>x</script>", None)
	assert "<script>" not in h
	assert "&lt;script&gt;" in h
	assert "nc-facility" in h


def test_facility_header_chi_ten_va_chi_logo():
	assert "<img" not in printing.facility_header("BV N95", None)
	h = printing.facility_header(None, "/files/n95_logo.png")
	assert 'src="/files/n95_logo.png"' in h
	assert "max-height:60px" in h
	both = printing.facility_header("BV N95", "/files/n95_logo.png")
	assert "BV N95" in both and "<img" in both


def test_nc_settings_co_truong_thong_tin_don_vi():
	import json
	from pathlib import Path

	p = Path(__file__).parents[2] / "nc_core/doctype/nc_settings/nc_settings.json"
	d = json.loads(p.read_text(encoding="utf-8"))
	f = {x["fieldname"]: x for x in d["fields"]}
	assert f["facility_section"]["fieldtype"] == "Section Break"
	assert f["facility_name"]["fieldtype"] == "Data" and f["facility_name"]["label"] == "Tên đơn vị"
	assert f["facility_logo"]["fieldtype"] == "Attach Image" and f["facility_logo"]["label"] == "Logo đơn vị"
	assert d["field_order"][:3] == ["facility_section", "facility_name", "facility_logo"]
