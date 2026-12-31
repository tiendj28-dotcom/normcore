"""NORM-115 T71: logic thuần của các mục không gấp (N9, N13, N15, N18, L6, C12)."""

from decimal import Decimal

from normcore.core.plain import strip_codes
from normcore.costing import explanation as ex
from normcore.costing.allocation import VOLUME_WARNING
from normcore.costing.engine import LINE_DIRECT, CostLine
from normcore.library.search import rank_by_match, relevance
from normcore.norm.validation import readiness_blockers
from normcore.procedure.approval import council_conclusion


def test_C12_bo_ma_noi_bo():
	assert strip_codes("Loại chi phí tạm (TBD-14)") == "Loại chi phí tạm"
	assert strip_codes("Quy tắc BR-ADJ-003: đổi mặt hàng") == "Quy tắc: đổi mặt hàng"
	assert strip_codes("Giá điện (đ/kWh)") == "Giá điện (đ/kWh)"
	assert strip_codes(None) is None


def test_N15_tach_cau_bo_ma_bo_trung():
	low = "Sản lượng thấp: M1 (3 test); M2 (4 test)"
	out = ex.split_messages(f"{low}; {VOLUME_WARNING}", VOLUME_WARNING)
	assert out[0] == low  # danh sách trong cùng một câu không bị cắt
	assert len(out) == 2 and "FR-" not in out[1]
	assert ex.split_messages(None, "") == []
	assert ex.split_messages("Khấu hao thiết bị hết thời gian sử dụng: ZERO") == [
		"Khấu hao thiết bị hết thời gian sử dụng: tính bằng 0"
	]


def test_N15_canh_bao_don_gia_lay_tu_dong():
	out = ex.line_warnings(
		[
			("Găng", "Đơn giá quá hạn tham chiếu; Đơn giá chưa xác minh"),
			("Găng", "Đơn giá chưa xác minh"),
			("Máy", "Khấu hao bị loại"),
		]
	)
	assert out == ["Găng: Đơn giá quá hạn tham chiếu", "Găng: Đơn giá chưa xác minh"]


def test_L6_nhan_phan_bo_va_gom_theo_buoc():
	assert ex.component_label("DRUG_SUPPLY") == "Thuốc, vật tư"
	assert ex.component_label("MANAGEMENT") == "Quản lý chung"
	line = lambda comp, amount, step: CostLine(LINE_DIRECT, comp, Decimal(amount), step)  # noqa: E731
	out = ex.direct_by_step([line("LABOR", 5, ""), line("LABOR", 10, "S2"), line("DRUG", 7, "S2")])
	assert [(s, t, len(rows)) for s, t, rows in out] == [("S2", Decimal(17), 2), ("", Decimal(5), 1)]


def test_N13_khop_ten_muc_dung_truoc():
	assert relevance("12. Đo điện tim", "đo điện tim") == 0
	assert relevance("Đo điện tim thường quy", "đo điện tim") == 1
	assert relevance("Kỹ thuật đo điện tim", "đo điện tim") == 2
	assert relevance("Điện tim: cách đo", "đo điện tim") == 3
	assert relevance("Siêu âm", "đo điện tim") == 4
	row = lambda no, head: {  # noqa: E731
		"doc_number": "A",
		"section_no": no,
		"heading": head,
		"validity_status": "Còn hiệu lực",
	}
	rows = [row("1", "Siêu âm"), row("2", "Kỹ thuật đo điện tim"), row("3", "Đo điện tim")]
	assert [r["section_no"] for r in rank_by_match(rows, "đo điện tim")] == ["3", "2", "1"]


def test_N13_chi_khop_noi_dung_thi_muc_nhac_nhieu_dung_truoc():
	row = lambda no, head, text: {  # noqa: E731
		"doc_number": "A",
		"section_no": no,
		"heading": head,
		"plain_text": text,
		"validity_status": "Còn hiệu lực",
	}
	rows = [
		row("1", "Trắc nghiệm", "đo huyết áp"),
		row("2", "Theo dõi", "Huyết áp lúc đầu, huyết áp sau 15 phút, huyết áp lúc về"),
		row("3", "Đo huyết áp", ""),
	]
	assert [r["section_no"] for r in rank_by_match(rows, "huyết áp")] == ["3", "2", "1"]


def test_N9_bo_trong_hoac_lech_quy_trinh_chua_du_dieu_kien():
	assert readiness_blockers([{"is_excluded": 0}], 0) == []
	assert len(readiness_blockers([], 0)) == 1
	assert len(readiness_blockers([{"is_excluded": 1}], 1)) == 2


def _ev(frm, to, user="u", detail=None):
	return {"from_state": frm, "to_state": to, "user": user, "event_time": "t", "detail": detail}


def test_N18_ket_luan_cua_lan_duyet_hien_tai():
	passed = _ev("Chờ hội đồng thẩm định", "Chờ ban hành", "thuky", "Đạt")
	assert council_conclusion([passed]) == {"by": "thuky", "at": "t", "text": "Đạt"}
	assert council_conclusion([passed, _ev("Chờ ban hành", "Đã ban hành")])["text"] == "Đạt"
	assert council_conclusion([passed, _ev("Chờ ban hành", "Nháp", detail="sửa")]) is None
	assert council_conclusion([]) is None
