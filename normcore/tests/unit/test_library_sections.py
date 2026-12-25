"""Tách mục (FR-LIB-003, FEAT-020). Không cần site."""

import os

from normcore.library.extract import ExtractionError, Page, join_split_words, needs_ocr
from normcore.library.sections import PART_KEYS, part_of, split_sections

QTKT = [
	Page(1, "1. ĐO ĐIỆN TIM\nI. ĐẠI CƯƠNG\nĐo điện tim là kỹ thuật ghi.\n1. Bác sĩ chỉ định"),
	Page(2, "II. CHỈ ĐỊNH\nMọi người bệnh nghi ngờ."),
	Page(3, "2. SIÊU ÂM BỤNG\nI. ĐẠI CƯƠNG\nSiêu âm bụng tổng quát."),
	Page(4, "3. NỘI SOI DẠ DÀY\nI. ĐẠI CƯƠNG\nNội soi."),
]


def test_FR_LIB_003_qtkt_moi_quy_trinh_la_mot_muc_cap_1():
	s = split_sections(QTKT, True)
	assert [x.section_no for x in s] == ["1", "2", "3"]
	assert [x.heading for x in s] == ["ĐO ĐIỆN TIM", "SIÊU ÂM BỤNG", "NỘI SOI DẠ DÀY"]
	assert [(x.page_from, x.page_to) for x in s] == [(1, 2), (3, 3), (4, 4)]
	assert "Đo điện tim là kỹ thuật ghi." in s[0].plain_text
	assert "Bác sĩ chỉ định" in s[0].plain_text  # "1. Bác sĩ" không phải tiêu đề cấp 1


def test_FR_LIB_003_van_ban_dieu_n():
	pages = [Page(1, "LUẬT KHÁM BỆNH\nĐiều 1. Phạm vi\nQuy định chung.\nĐiều 2a: Giải thích\nTừ ngữ.")]
	s = split_sections(pages, False)
	assert [x.section_no for x in s] == ["0", "Điều 1", "Điều 2a"]
	assert s[0].heading == "Phần mở đầu" and s[0].plain_text == "LUẬT KHÁM BỆNH"
	assert s[1].heading == "Phạm vi"


def test_FR_LIB_003_dieu_khong_co_tieu_de_dung_so_muc():
	s = split_sections([Page(1, "Điều 7\nNội dung")], False)
	assert s[0].heading == "Điều 7"


def test_FR_LIB_003_khong_tieu_de_thi_moi_trang_mot_muc():
	s = split_sections([Page(1, "abc"), Page(2, "  "), Page(3, "def")], True)
	assert [(x.section_no, x.page_from) for x in s] == [("Trang 1", 1), ("Trang 3", 3)]


def test_FR_LIB_003_phan_mo_dau_khong_tieu_de_khong_tao_muc_0():
	s = split_sections([Page(1, "chỉ có lời nói đầu")], False)
	assert [x.section_no for x in s] == ["Trang 1"]


def test_FR_LIB_003_docx_khong_trang_thanh_mot_muc():
	s = split_sections([Page(None, "\nTên tài liệu\nNội dung")], False)
	assert len(s) == 1 and s[0].section_no == "1" and s[0].heading == "Tên tài liệu"
	assert s[0].page_from is None and s[0].page_to is None


def test_FR_LIB_003_so_muc_lap_them_hau_to():
	pages = [Page(1, "3. QUY TRÌNH A\nx"), Page(2, "3. QUY TRÌNH B\ny")]
	assert [x.section_no for x in split_sections(pages, True)] == ["3", "3-2"]


def test_FR_LIB_003_heading_cat_140_ky_tu():
	s = split_sections([Page(1, "1. " + "A" * 200 + "\nx")], True)
	assert len(s[0].heading) == 140


def test_FR_LIB_005_khong_co_chu_thi_loi():
	# không import pytest: bước "run-tests --app" của CI trên site không cài pytest
	try:
		split_sections([Page(1, " \n "), Page(2, "")], True)
	except ExtractionError as e:
		assert "Không tách được mục nào" in str(e)
	else:
		raise AssertionError("phải ném ExtractionError")


def test_FR_LIB_004_needs_ocr():
	assert needs_ocr([])
	assert needs_ocr([Page(1, ""), Page(2, "ab")])
	assert not needs_ocr([Page(1, "x" * 30)])


# ---- AMD-QTKT-01: văn bản QTKT thật của Bộ Y tế (trích "HD QTKT Hô hấp - Tập 1.1", QĐ 3375/QĐ-BYT) ----
_FIXTURE = os.path.join(os.path.dirname(__file__), "..", "fixtures", "qtkt", "ho_hap_tap_1_1_trich.txt")


def _ho_hap_pages():
	with open(_FIXTURE, encoding="utf-8") as fh:
		raw = fh.read().split("\f")
	# trang 1 là trích mục lục (trang 9 của tập); trang sau là trang 53 trở đi
	return [Page(9, raw[0])] + [Page(53 + i, t) for i, t in enumerate(raw[1:])]


def _procedures():
	return [s for s in split_sections(_ho_hap_pages(), True) if s.heading != "Phần mở đầu"]


def test_TC_LIB_09_moi_quy_trinh_la_mot_muc_va_du_8_phan():
	s = _procedures()
	assert [(x.section_no, x.heading) for x in s] == [
		("7", "CHỌC RỬA MÀNG PHỔI DƯỚI HƯỚNG DẪN CỦA SIÊU ÂM"),
		("8", "BƠM RỬA KHOANG MÀNG PHỔI QUA DẪN LƯU MÀNG PHỔI"),
	]
	p7 = s[0]
	assert p7.missing_parts == []
	assert set(p7.parts) == set(PART_KEYS)
	assert p7.parts["indications"] == "- Tràn mủ màng phổi, ổ cặn màng phổi.\n- Tràn máu màng phổi cũ."
	assert p7.parts["preparation"].startswith("5.1. Người thực hiện")
	assert "5.8. Kiểm tra hồ sơ và người bệnh" in p7.parts["preparation"]
	assert "b. Thuốc xử trí cấp cứu" in p7.parts["preparation"]
	assert p7.parts["steps"].startswith("6.1. Bước 1:")
	assert "6.6. Kết thúc kỹ thuật" in p7.parts["steps"]
	assert p7.parts["monitoring"].startswith("7.1. Tai biến trong khi thực hiện kỹ thuật")
	assert p7.parts["references"].startswith("1. Bộ Y tế, Hướng dẫn quy trình kỹ thuật Nội khoa")
	assert (p7.page_from, p7.page_to) == (53, 56)
	# DI-08: mỗi phần là chuỗi con của văn bản thuần của mục
	assert all(v in p7.plain_text for v in p7.parts.values())
	# quy trình 8 bị cắt sau "2. CHỈ ĐỊNH": các phần sau được báo thiếu
	assert s[1].missing_parts == [
		"contraindications",
		"cautions",
		"preparation",
		"steps",
		"monitoring",
		"references",
	]


def test_TC_LIB_10_bo_muc_luc_chu_ky_so_va_so_trang():
	secs = split_sections(_ho_hap_pages(), True)
	assert secs[0].heading == "Phần mở đầu"  # mục lục chỉ còn là phần mở đầu, không tạo quy trình
	allt = "\n".join(x.plain_text for x in secs)
	assert "kcb_" not in allt
	assert not any(ln.strip().isdigit() for ln in allt.splitlines())
	# các dòng "1. ĐẠI CƯƠNG" … "7. THEO DÕI" nằm trong quy trình, không mở mục mới
	assert len(_procedures()) == 2


def test_FR_LIB_014_ten_nhieu_dong_va_thieu_khoang_trang():
	pages = [
		Page(
			1,
			"26. NỘI SOI PHẾ QUẢN ỐNG MỀM\nQUA MẶT NẠ THANH QUẢN (Không hoặc có sinh thiết)\n\n1. ĐẠI CƯƠNG\nNội soi.\n"
			"2. CHỈ ĐỊNH\n- Ho ra máu.\n34.PHẪU THUẬT GHÉP VẬT LIỆU\n1.ĐẠI CƯƠNG\nGhép.\nTÀI LIỆU THAM KHẢO\n1. Sách.",
		)
	]
	s = split_sections(pages, True)
	assert [(x.section_no, x.heading) for x in s] == [
		("26", "NỘI SOI PHẾ QUẢN ỐNG MỀM QUA MẶT NẠ THANH QUẢN (Không hoặc có sinh thiết)"),
		("34", "PHẪU THUẬT GHÉP VẬT LIỆU"),
	]
	assert s[0].parts["indications"] == "- Ho ra máu."
	assert s[1].parts["overview"] == "Ghép." and s[1].parts["references"] == "1. Sách."


def test_FR_LIB_014_ten_ky_thuat_trung_tu_khoa_phan_van_la_quy_trinh():
	pages = [
		Page(
			1, "5. THEO DÕI ĐIỆN TIM 24 GIỜ\n1. ĐẠI CƯƠNG\nHolter.\n7. THEO DÕI VÀ XỬ TRÍ TAI BIẾN\n- Dị ứng."
		)
	]
	s = split_sections(pages, True)
	assert [x.heading for x in s] == ["THEO DÕI ĐIỆN TIM 24 GIỜ"]
	assert s[0].parts["monitoring"] == "- Dị ứng."


def test_part_of_nhan_ca_so_la_ma_va_cach_viet_khac():
	assert part_of("II. CHỈ ĐỊNH") == "indications"
	assert part_of("3. CHỐNG CHỈ ĐỊNH") == "contraindications"
	assert part_of("6. CÁC BƯỚC TIẾN HÀNH") == "steps"
	assert part_of("6. TIẾN HÀNH QTKT") == "steps"
	assert part_of("7. THEO DÕI VÀ NGUYÊN TẮC XỬ LÝ TAI BIẾN, BIẾN CHỨNG") == "monitoring"
	assert part_of("TÀI LIỆU THAM KHẢO") == "references"
	assert part_of("1. Bác sĩ chỉ định") is None
	assert part_of("5.1. Người thực hiện") is None


def test_van_ban_khong_phai_qtkt_khong_co_phan():
	s = split_sections([Page(1, "Điều 1. Phạm vi\nQuy định chung.")], False)
	assert s[0].parts is None and s[0].missing_parts == []


def test_tieu_de_phan_bien_the_tap_tao_hinh():
	"""Tiêu đề phần gặp trong tập Tạo hình - Thẩm mỹ: gạch đầu dòng, gõ sai, ngắt dòng, viết thường."""
	assert part_of("- 6.TIẾN HÀNH QUY TRÌNH KỸ THUẬT") == "steps"
	assert part_of("3. CHỐNG CHỈ DỊNH") == "contraindications"
	assert part_of("3.CHỐNG CHỈ") == "contraindications"
	assert part_of("6. Tiến hành quy trình kỹ thuật") == "steps"
	assert part_of("7. Theo dõi và xử trí tai biến:") == "monitoring"
	# câu nội dung hoặc sai số phần thì không phải tiêu đề
	assert part_of("7. Theo dõi mạch, huyết áp mỗi 15 phút") is None
	assert part_of("2. Theo dõi và xử trí tai biến") is None


def test_chong_chi_dinh_ngat_dong_bo_duoi_tieu_de():
	text = (
		"5. PHẪU THUẬT THỬ\n1. ĐẠI CƯƠNG\nMô tả.\n2. CHỈ ĐỊNH\n- A.\n3.CHỐNG CHỈ\nĐỊNH\n- B.\n4. THẬN TRỌNG\n- C.\n"
		"5. CHUẨN BỊ\n5.1. Người thực hiện\n- Tiến hành quy trình kỹ thuật\n6. Tiến hành quy trình kỹ thuật\n6.1. Bước 1: Rạch da.\n"
		"7. THEO DÕI VÀ XỬ TRÍ TAI BIẾN\n7.1. Theo dõi\nTÀI LIỆU THAM KHẢO\n1. Sách."
	)
	s = next(x for x in split_sections([Page(1, text)], True) if x.section_no == "5")
	assert s.parts["contraindications"] == "- B."
	assert s.parts["steps"] == "6.1. Bước 1: Rạch da."
	assert s.missing_parts == []
	assert all(v in s.plain_text for v in s.parts.values())


# Mẫu đề cương QTKT xét nghiệm (HD QTKT Vi sinh 2025): tên quy trình viết thường, 6 phần khác mẫu lâm sàng.
VI_SINH = """1. Vi khuẩn nhuộm soi
1. ĐẠI CƯƠNG
1.1. Mục đích của kỹ thuật
Phát hiện vi khuẩn.
2. CHUẨN BỊ
2.1. Người thực hiện
3. AN TOÀN
- Phòng xét nghiệm thực hiện cấp độ ATSH.
4. CÁC BƯỚC TIẾN HÀNH
4.1. Các bước thực hiện
4.1.1. Xử lý bệnh phẩm.
4.2. Nhận định kết quả
4.3. Trả kết quả và lưu trữ hồ sơ
5. NHỮNG SAI SÓT VÀ XỬ TRÍ
- Mẫu không đạt: lấy lại mẫu.
6. TIÊU CHUẨN ĐÁNH GIÁ VÀ ĐẢM BẢO CHẤT LƯỢNG
- Nội kiểm đạt.
TÀI LIỆU THAM KHẢO
1. Bộ Y tế.
2. AFB trực tiếp nhuộm
Ziehl-Neelsen
1. ĐẠI CƯƠNG
Phát hiện AFB.
2. CHUẨN BỊ
- Kính hiển vi.
"""


def test_mau_xet_nghiem_ten_viet_thuong_va_6_phan():
	secs = [s for s in split_sections([Page(1, VI_SINH)], True) if s.parts is not None]
	assert [(s.section_no, s.heading) for s in secs] == [
		("1", "Vi khuẩn nhuộm soi"),
		("2", "AFB trực tiếp nhuộm Ziehl-Neelsen"),
	]
	p = secs[0].parts
	assert list(p) == ["overview", "preparation", "safety", "steps", "errors", "quality", "references"]
	assert secs[0].missing_parts == []
	assert p["safety"] == "- Phòng xét nghiệm thực hiện cấp độ ATSH."
	assert p["errors"] == "- Mẫu không đạt: lấy lại mẫu."
	assert p["quality"] == "- Nội kiểm đạt."
	assert p["steps"].startswith("4.1. Các bước thực hiện")


def test_ten_quy_trinh_thieu_dau_cham_sau_so():
	text = "TÀI LIỆU THAM KHẢO\n5. Fink MD. Local Flaps. Elsevier; 2021.\n178 PHẪU THUẬT TẠO HÌNH BẰNG GHÉP DA\n1. ĐẠI CƯƠNG\nNội dung."
	secs = [s for s in split_sections([Page(1, "1. CẮT LỌC VẾT THƯƠNG\n1. ĐẠI CƯƠNG\nA.\n" + text)], True)]
	assert [(s.section_no, s.heading) for s in secs] == [
		("1", "CẮT LỌC VẾT THƯƠNG"),
		("178", "PHẪU THUẬT TẠO HÌNH BẰNG GHÉP DA"),
	]


# ---- AMD-QTKT-02: tên quy trình không có số ở đầu dòng ----
def test_AMD_QTKT_02_so_dung_rieng_dong_va_loi_phong():
	run = "500 QUY TRÌNH KỸ THUẬT GÂY MÊ HỒI SỨC"
	pages = [
		Page(1, f"{run}\n 1 \n01\nQUI TRÌNH GÂY TÊ TỦY SỐNG\nBÀN CHÂN BẸT\nI. ĐẠI CƢƠNG\nĐƣợc dùng."),
		Page(
			2, f"{run}\n 2 \nV. Các bước tiến hành\nTiêm.\nVI. TAI BIẾN VÀ XỬ TRÍ\nNôn.\n02\nGÂY MÊ TIM MẠCH"
		),
		Page(3, f"{run}\n 3 \n.I-ĐẠI CƢƠNG\nGây mê."),
		*[Page(n, f"{run}\n {n} \nnội dung {n}") for n in range(4, 30)],
	]
	s = split_sections(pages, True)
	assert [(x.section_no, x.heading) for x in s if x.section_no != "0"] == [
		("1", "QUI TRÌNH GÂY TÊ TỦY SỐNG BÀN CHÂN BẸT"),
		("2", "GÂY MÊ TIM MẠCH"),
	]
	first = next(x for x in s if x.section_no == "1")
	assert first.parts["overview"] == "Được dùng."
	assert first.parts["steps"] == "Tiêm." and first.parts["monitoring"].startswith("Nôn.")
	assert all(run not in x.plain_text for x in s)


def test_AMD_QTKT_02_ten_viet_thuong_khong_danh_so_o_dau_trang():
	pages = [
		Page(12, "12\nMỤC LỤC\n1. Albumin: nước tiểu ........ 13"),
		Page(13, "13\nAlbumin: mg/L: nước tiểu: Định lượng\n1. ĐẠI CƯƠNG\nA."),
		Page(14, "14\n2. CHUẨN BỊ\nB."),
		Page(15, "15\nHemoglobin: phân: Định lượng\n1. ĐẠI CƯƠNG\nC."),
	]
	s = [x for x in split_sections(pages, True) if x.section_no != "0"]
	assert [(x.section_no, x.heading, x.page_from, x.page_to) for x in s] == [
		("1", "Albumin: mg/L: nước tiểu: Định lượng", 13, 14),
		("2", "Hemoglobin: phân: Định lượng", 15, 15),
	]


def test_AMD_QTKT_02_hai_phan_con_trong_mot_quy_trinh():
	text = (
		"4. KIỂM SOÁT KALI MÁU\nI. TĂNG KALI MÁU\n1. ĐẠI CƯƠNG\nTăng.\n7. THEO DÕI\n7.3. Biến chứng muộn\n- Không.\n"
		"II. HẠ KALI MÁU\n1. ĐẠI CƯƠNG\nHạ.\n5. KIỂM SOÁT NATRI\n1. ĐẠI CƯƠNG\nNatri."
	)
	s = split_sections([Page(None, text)], True)
	assert [(x.section_no, x.heading) for x in s] == [
		("4", "KIỂM SOÁT KALI MÁU I. TĂNG KALI MÁU"),
		("4-2", "KIỂM SOÁT KALI MÁU II. HẠ KALI MÁU"),
		("5", "KIỂM SOÁT NATRI"),
	]
	assert s[0].parts["overview"] == "Tăng." and s[1].parts["overview"] == "Hạ."


def test_AMD_QTKT_02_noi_am_tiet_bi_tach_khong_doi_chu():
	good = "phẫu thuật thuốc được mở quản uống " * 3
	text = "ph ẫu thu ật, thu ốc đư ợc, qu ản, u ống. Cho ăn. Lưu ý. Mở 5 m ở. Xẹp ph ổi"
	out = join_split_words([Page(1, good), Page(2, text)])[1].text
	assert out == "phẫu thuật, thuốc được, quản, uống. Cho ăn. Lưu ý. Mở 5 m ở. Xẹp ph ổi"
