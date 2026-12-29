"""NORM-115 T18 (TD 4.6; G48, ASM-NORM115-07): tách bước theo bảng "Các bước | Nội dung"."""

from pathlib import Path

from normcore.procedure import ai_draft as d

SAMPLE = (Path(__file__).parent / "data" / "norm115_2633_qt10_steps.txt").read_text(encoding="utf-8")


def steps():
	return d.split_steps(SAMPLE)


def test_a_chin_buoc_dung_thu_tu_va_giai_doan():
	out = steps()
	assert [s[2] for s in out] == ["Chuẩn bị"] + ["Thực hiện"] * 6 + ["Kết thúc", "Thực hiện"]
	assert out[0][0] == "Xử lý bệnh phẩm: theo quy trình của phòng xét nghiệm."
	assert out[7][0] == "Nhận định kết quả"
	assert out[8][0] == "Trả kết quả và lưu trữ hồ sơ"


def test_b_sau_buoc_thuc_hien_dung_ten():
	names = [s[0] for s in steps() if s[2] == "Thực hiện"][:6]
	assert names == [
		"Làm tiêu bản giọt máu đặc và giọt máu đàn để khô.",
		"Cố định giọt máu đàn bằng cồn 96°.",
		"Pha dung dịch Giemsa cốt với dung dịch đệm nồng độ 10%.",
		"Nhuộm lam với dung dịch Giemsa đã pha để 10 phút.",
		"Rửa nước, để khô.",
		"Quan sát kính hiển vi vật kính 100X.",
	]


def test_c_khong_con_tieu_de_bang():
	for title, body, _phase in steps():
		for text in (title, body):
			assert "Các bước Nội dung" not in text
			assert "Các bước thực hiện" not in text


def test_d_mo_ta_la_chuoi_con_cua_nguon():
	for _title, body, _phase in steps():
		assert body in SAMPLE


def test_e_dong_bang_ngat_sang_dong_hai_duoc_noi():
	text = "4.1. Các bước thực hiện\nCác bước Nội dung\n1 Làm lam\ntiếp tục dòng một.\n2 Rửa nước.\n"
	out = d.split_steps(text)
	assert [s[0] for s in out] == ["Làm lam tiếp tục dòng một.", "Rửa nước."]
	assert out[0][1] == "Làm lam\ntiếp tục dòng một."
	assert out[0][1] in text


def test_f_khong_bang_giu_cach_cu():
	out = d.split_steps("6.1. Bước một\n- Rửa.\n6.2. Bước hai\n- Lau.")
	assert [s[0] for s in out] == ["Bước một", "Bước hai"]
	assert d.split_table_rows("6.1. Bước một\n- Rửa.") is None
