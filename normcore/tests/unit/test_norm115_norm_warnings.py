"""NORM-115 T07 (TD 4.4; G34): cảnh báo bộ định mức."""

from normcore.norm.validation import lock_warnings

STEPS = [{"step_id": "S001", "step_title": "A"}, {"step_id": "S002", "step_title": "B"}]


def line(line_id, step, missing=False, excluded=False):
	return {
		"line_id": line_id,
		"item_label": f"mục {line_id}",
		"step_id": step,
		"missing_price": missing,
		"is_excluded": excluded,
	}


def test_dong_thieu_don_gia():
	out = lock_warnings([line("L1", "S001", missing=True), line("L2", "S001")], STEPS)
	assert out["lines_missing_price"] == [{"line_id": "L1", "item_label": "mục L1"}]


def test_dong_loai_khoi_tinh_khong_bi_bao():
	out = lock_warnings([line("L1", "S001", missing=True, excluded=True), line("L2", "S002")], STEPS)
	assert out["lines_missing_price"] == []


def test_buoc_chua_co_nguon_luc():
	out = lock_warnings([line("L1", "S001")], STEPS)
	assert out["steps_without_resources"] == [{"step_id": "S002", "step_title": "B"}]


def test_khong_co_gi_de_bao():
	out = lock_warnings([line("L1", "S001"), line("L2", "S002")], STEPS)
	assert out == {"lines_missing_price": [], "steps_without_resources": []}
