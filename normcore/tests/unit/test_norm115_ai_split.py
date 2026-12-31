"""NORM-115 T18 (TD 4.6; G48, ASM-NORM115-07): tách bước theo bảng "Các bước | Nội dung"."""

from pathlib import Path

from normcore.procedure import ai_draft as d

SAMPLE = (Path(__file__).parent / "data" / "norm115_2633_qt10_steps.txt").read_text(encoding="utf-8")


def steps():
	return d.split_steps(SAMPLE)


def test_a_chin_buoc_dung_thu_tu_va_giai_doan():
	out = steps()
	assert [s[2] for s in out] == ["Chuẩn bị"] + ["Thực hiện"] * 7 + ["Kết thúc"]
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


GRAM = (Path(__file__).parent / "data" / "norm115_2633_qt1_steps.txt").read_text(encoding="utf-8")


def test_N4_nhuom_gram_moi_thao_tac_mot_buoc():
	"""QĐ 2633 quy trình 1 (QT-28.1-K01-v1): 8 gạch đầu dòng là 8 bước, đọc kết quả trước khi trả kết quả.

	NORM-117 YC-28 đổi hai chỗ: "Tiến hành kỹ thuật" tách khỏi bước xử lý bệnh phẩm; tên bước dài không cụt giữa chữ.
	"""
	out = d.split_steps(GRAM)
	assert [(t, p) for t, _b, p in out] == [
		("Xử lý bệnh phẩm: theo quy trình của phòng xét nghiệm.", "Chuẩn bị"),
		("Tiến hành kỹ thuật: theo quy trình của phòng xét nghiệm.", "Thực hiện"),
		("Chuẩn bị tiêu bản nhuộm", "Thực hiện"),
		("Nhỏ dung dịch tím gentian, phủ kín nơi dàn đồ phiến, để trong 1 phút", "Thực hiện"),
		("Đổ dung dịch tím gentian, rửa tiêu bản dưới vòi nước chảy nhẹ", "Thực hiện"),
		("Nhỏ dung dịch lugol, để trong 1 phút", "Thực hiện"),
		("Đổ dung dịch lugol, rửa nước", "Thực hiện"),
		("Tẩy màu", "Thực hiện"),
		("Nhỏ dung dịch đỏ fuchsin (hoặc safranin), để trong 1 phút", "Thực hiện"),
		("Rửa nước kỹ, để khô tiêu bản, soi kính hiển vi.", "Thực hiện"),
		("Nhận định kết quả", "Thực hiện"),
		("Trả kết quả và lưu trữ hồ sơ", "Kết thúc"),
	]
	assert all(body and body in GRAM for _t, body, _p in out)
	assert out[7][1].endswith("rửa nước ngay.")  # mô tả giữ đủ câu dù tên bước rút gọn


def test_YC28_ten_buoc_dai_cat_o_cho_tron_nghia():
	assert d.step_title("Rửa   nước.\n") == "Rửa nước."
	dai = "Rửa tiêu bản dưới vòi nước chảy nhẹ, " + "để ráo nước rồi soi trên kính hiển vi " * 4
	assert d.step_title(dai) == "Rửa tiêu bản dưới vòi nước chảy nhẹ"
	lien = d.step_title("để ráo nước rồi soi trên kính hiển vi " * 5)
	assert (
		len(lien) <= d.MAX_STEP_TITLE
		and lien.endswith("…")
		and lien[:-1].split()[-1] in "để ráo nước rồi soi trên kính hiển vi".split()
	)
	assert len(d.step_title("x" * 300)) <= d.MAX_STEP_TITLE


def test_N4_muc_con_va_cau_moi():
	text = (
		"4.1. Các bước thực hiện\n4.1.1. Lấy bệnh phẩm\n- Lau sạch.\n- Dàn dịch.\n4.1.2. Nhuộm\n- Bước 1: Cố định.\n"
		"Lưu ý: không để khô.\nRửa lại bằng nước\ncất.\n4.2. Nhận định kết quả\n- Đọc.\n- Ghi."
	)
	out = d.split_steps(text)
	assert [(t, p) for t, _b, p in out] == [
		("Lau sạch.", "Chuẩn bị"),
		("Dàn dịch.", "Chuẩn bị"),
		("Cố định. Lưu ý: không để khô.", "Thực hiện"),
		("Rửa lại bằng nước cất.", "Thực hiện"),
		("Nhận định kết quả", "Thực hiện"),
	]
	assert all(body in text for _t, body, _p in out)


def test_N4_bang_ngat_tieu_de_va_dong_dau_mat_so():
	text = "4.1. Các bước thực hiện\nCác\nbước Nội dung\nPha loãng mẫu.\n2 Lắc đều.\nCác\nbước Nội dung\n3 Đọc máy.\n"
	out = d.split_steps(text)
	assert [s[0] for s in out] == ["Pha loãng mẫu.", "Lắc đều.", "Đọc máy."]


def test_N4_lay_benh_pham_tung_loai_khong_tach():
	"""Các mục con là lựa chọn theo loại tổn thương, không phải thao tác nối tiếp: giữ một bước."""
	text = "4.1. Lấy bệnh phẩm\n4.1.1. Vết loét:\n- Bước 1: Lau.\n- Bước 2: Kẹp.\n4.1.2. Hạch:\n- Bước 1: Cố định."
	assert [s[0] for s in d.split_steps(text)] == ["Lấy bệnh phẩm"]
