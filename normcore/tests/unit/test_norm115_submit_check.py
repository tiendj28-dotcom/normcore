"""NORM-115 T03 (TD 4.1; G1, G35): cảnh báo khi gửi duyệt."""

from normcore.procedure.validation import section_errors, submit_warnings

LABELS = {"overview": "Đại cương", "indications": "Chỉ định"}


def test_phan_trong_va_html_rong():
	sections = {"overview": None, "indications": "<p></p>", "extra": "  "}
	out = submit_warnings(sections, [], [], LABELS)
	assert [e["key"] for e in out["empty_sections"]] == ["overview", "indications", "extra"]
	assert out["empty_sections"][0]["label"] == "Đại cương"
	assert out["empty_sections"][2]["label"] == "extra"


def test_phan_trong_la_loi_neu_ten_phan():
	sections = {"overview": "<p>&nbsp;</p>", "indications": "Không có", "extra": None}
	assert section_errors(sections, LABELS) == [
		'Phần Đại cương còn trống; không áp dụng thì ghi "Không có"',
		'Phần extra còn trống; không áp dụng thì ghi "Không có"',
	]
	assert section_errors({"overview": "<p>Không có</p>"}, LABELS) == []


def test_phan_co_chu_khong_bi_bao():
	out = submit_warnings({"overview": "<p>Nội <b>dung</b></p>"}, [], [], LABELS)
	assert out["empty_sections"] == []


def test_buoc_khong_nguon_luc():
	steps = [{"step_id": "S001", "step_title": "A"}, {"step_id": "S002", "step_title": "B"}]
	resources = [{"step_id": "S001"}]
	out = submit_warnings({}, steps, resources, LABELS)
	assert out["steps_without_resources"] == [{"step_id": "S002", "step_title": "B"}]
