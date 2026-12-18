"""Kết quả AI bọc trong khung markdown vẫn đọc được (lỗi thấy khi thử FEAT-024 với Anthropic thật)."""

import pytest

from normcore.ai import prompts


def test_json_tran():
	assert prompts.loads_output('{"a": 1}') == {"a": 1}


def test_json_trong_khung_markdown():
	assert prompts.loads_output('```json\n{"a": [1, 2]}\n```') == {"a": [1, 2]}
	assert prompts.loads_output('\n```\n{"a": 1}\n```\n') == {"a": 1}


def test_khung_khong_dong_van_doc_duoc():
	assert prompts.loads_output('```json\n{"a": 1}') == {"a": 1}


def test_khong_phai_json_van_bao_loi():
	with pytest.raises(ValueError):
		prompts.loads_output("Xin lỗi, tôi không thể soạn.")
	with pytest.raises(ValueError):
		prompts.loads_output("```json\n```")
	with pytest.raises(ValueError):
		prompts.loads_output("")


def test_ai_tra_loi_chu_thuong_thi_hien_loi_ai():
	"""AMD-QTKT-01: AI giải thích hay từ chối bằng markdown thì người dùng đọc được lời AI."""
	from normcore.ai.prompts import NOT_JSON_SHOWN_CHARS
	from normcore.ai.prompts import not_json_error as _not_json_error

	msg = _not_json_error("# Chưa thể soạn\nYêu cầu không khớp dịch vụ.", ValueError("x"))
	assert msg.startswith("AI không trả về bản nháp mà trả lời:\n# Chưa thể soạn")
	long = _not_json_error("a" * (NOT_JSON_SHOWN_CHARS + 50), ValueError("x"))
	assert long.endswith("…") and len(long) < NOT_JSON_SHOWN_CHARS + 60
	# JSON hỏng thì vẫn là lỗi cú pháp
	assert _not_json_error('{"a": ', ValueError("hỏng")) == "Kết quả AI không phải JSON hợp lệ: hỏng"
	assert _not_json_error("", ValueError("rỗng")).endswith("rỗng")
