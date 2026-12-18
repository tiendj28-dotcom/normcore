"""AMD-QTKT-01: bản nháp AI phải là nguyên văn văn bản QTKT của Bộ (FR-AI-019..021). Không cần site.

Nguồn là quy trình số 7 "Chọc rửa màng phổi dưới hướng dẫn của siêu âm" (HD QTKT Hô hấp - Tập 1.1),
tách bằng bộ tách thật từ mẫu trích trong tests/fixtures/qtkt.
"""

import json
import os
import re

from normcore.library.extract import Page
from normcore.library.sections import split_sections
from normcore.procedure import ai_draft as d

_FIXTURE = os.path.join(os.path.dirname(__file__), "..", "fixtures", "qtkt", "ho_hap_tap_1_1_trich.txt")
FOLLOW, DEVIATION, NONE = "Theo hướng dẫn", "Khác biệt", "Chưa có căn cứ"


def _p7():
	with open(_FIXTURE, encoding="utf-8") as fh:
		raw = fh.read().split("\f")
	pages = [Page(9, raw[0])] + [Page(53 + i, t) for i, t in enumerate(raw[1:])]
	return next(s for s in split_sections(pages, True) if s.section_no == "7")


P7 = _p7()
# nguồn như get_draft_sources trả: procedure_parts lưu chuỗi JSON trong CSDL
SRC = [
	{
		"name": "LS-7",
		"legal_document": "LD-HH",
		"plain_text": P7.plain_text,
		"procedure_parts": json.dumps(P7.parts, ensure_ascii=False),
	}
]


def _cit(quote, rel=FOLLOW, **kw):
	return dict({"section": "LS-7", "quote": quote, "relation": rel}, **kw)


def _steps_of(text):
	"""Tách phần 6 thành các mục 6.n như mẫu lệnh v3 yêu cầu AI làm."""
	chunks = re.split(r"\n(?=6\.\d+\.)", text)
	out = []
	for ch in chunks:
		head, _, body = ch.partition("\n")
		out.append((head.strip(), (body or head).strip()))
	return out


def faithful():
	"""Kết quả AI chép đúng nguyên văn (giả lập)."""
	secs = {
		key: {"text": P7.parts[part], "citations": [_cit(P7.parts[part].splitlines()[0])]}
		for key, part in d.SOURCE_PART.items()
	}
	secs["references"]["text"] += "\nQĐ 3375/QĐ-BYT - HD QTKT Hô hấp Tập 1.1, quy trình số 7"
	steps = []
	for title, body in _steps_of(P7.parts["steps"]):
		steps.append(
			{
				"phase": "Kết thúc" if "Kết thúc" in title else "Thực hiện",
				"step_title": title,
				"description": body,
				"reference_minutes": None,
				"resources": [],
				"citations": [_cit(body.splitlines()[0])],
			}
		)
	return {"sections": secs, "steps": steps}


def test_nguon_dung_cau_truc_quy_trinh_7():
	assert P7.heading == "CHỌC RỬA MÀNG PHỔI DƯỚI HƯỚNG DẪN CỦA SIÊU ÂM" and P7.missing_parts == []
	assert len(_steps_of(P7.parts["steps"])) == 6


def test_TC_AI_12_chep_nguyen_van_moi_o_theo_huong_dan():
	r = d.build_rows(d.parse_draft(faithful()), SRC, "Không có yêu cầu khác")
	assert r.rejected == 0 and r.verbatim_flags == ()
	assert all(rows[0]["relation"] == FOLLOW for rows in r.citations.values())
	assert "Tràn mủ màng phổi, ổ cặn màng phổi." in r.sections["indications"]
	assert len(r.steps) == 6 and r.steps[-1]["phase"] == "Kết thúc"


def test_TC_AI_13_viet_lai_ma_ghi_theo_huong_dan_bi_doi_thanh_khac_biet():
	data = faithful()
	data["sections"]["contraindications"]["text"] = "- Rò phế quản màng phổi; rối loạn huyết động, đông máu."
	r = d.build_rows(d.parse_draft(data), SRC, "yc")
	c = r.citations[("section", "contraindications")][0]
	assert c["relation"] == DEVIATION and c["deviation_reason"] == ""
	assert r.verbatim_flags == ("Chống chỉ định",)
	assert any("Chống chỉ định" in w and "Khác biệt" in w for w in r.warnings)
	assert r.citations[("section", "indications")][0]["relation"] == FOLLOW


def test_TC_AI_14_khac_biet_theo_yeu_cau_giu_ly_do():
	data = faithful()
	step = data["steps"][3]
	step["description"] = step["description"].replace("16-18G", "14G")
	step["citations"] = [_cit(step["citations"][0]["quote"], DEVIATION, request_excerpt="dùng kim luồn 14G")]
	r = d.build_rows(d.parse_draft(data), SRC, "Khoa dùng kim luồn 14G.")
	c = r.citations[("step", 3)][0]
	assert c["relation"] == DEVIATION and "14G" in c["deviation_reason"]
	assert r.verbatim_flags == ()
	assert all(r.citations[("step", i)][0]["relation"] == FOLLOW for i in (0, 1, 2, 4, 5))


def test_FR_AI_020_buoc_tu_viet_bi_gan_khac_biet():
	data = faithful()
	data["steps"][1]["description"] = "Chọn vị trí chọc theo kinh nghiệm của bác sĩ."
	r = d.build_rows(d.parse_draft(data), SRC, "yc")
	assert r.citations[("step", 1)][0]["relation"] == DEVIATION
	assert r.verbatim_flags == ("Bước 2",)


def test_tai_lieu_tham_khao_thieu_muc_cua_bo_la_khac_biet():
	data = faithful()
	data["sections"]["references"]["text"] = "QĐ 3375/QĐ-BYT"
	r = d.build_rows(d.parse_draft(data), SRC, "yc")
	assert r.citations[("section", "references")][0]["relation"] == DEVIATION


def test_nguon_khong_co_phan_thi_khong_kiem():
	src = [dict(SRC[0], procedure_parts=None)]
	data = faithful()
	data["sections"]["contraindications"]["text"] = "viết lại"
	r = d.build_rows(d.parse_draft(data), src, "yc")
	assert r.citations[("section", "contraindications")][0]["relation"] == FOLLOW


def test_TC_AI_15_dung_khung_khong_noi_dung_chuyen_mon():
	r = d.skeleton_rows()
	assert set(r.sections) == set(d.SECTION_KEYS)
	assert r.sections["indications"] == "" and r.sections["overview"] == ""
	assert "5.8. Kiểm tra hồ sơ và người bệnh" in r.sections["preparation_notes"]
	assert "7.3. Biến chứng muộn" in r.sections["monitoring"]
	assert [s["step_title"] for s in r.steps] == ["Kết thúc quy trình"] and r.resources == [[]]
	assert all([c["relation"] for c in rows] == [NONE] for rows in r.citations.values())
	assert len(r.citations) == len(d.SECTION_KEYS) + 1


def test_ghi_chu_cua_ai_thanh_canh_bao():
	data = faithful()
	data["notes"] = ["Yêu cầu nói về vết thương da đầu, không khớp dịch vụ; đã bỏ qua.", "", None]
	r = d.build_rows(d.parse_draft(data), SRC, "yc")
	notes = [w for w in r.warnings if w.startswith("AI ghi chú: ")]
	assert notes == ["AI ghi chú: Yêu cầu nói về vết thương da đầu, không khớp dịch vụ; đã bỏ qua."]


def test_nguon_gui_ai_co_so_hieu_va_ten_van_ban():
	from normcore.ai import guard

	src = guard.build_source(
		"NC Legal Section",
		dict(SRC[0], doc_number="3375/QĐ-BYT", doc_title="HD QTKT Hô hấp - Tập 1.1", secret="x"),
	)
	assert src["doc_number"] == "3375/QĐ-BYT" and src["doc_title"] == "HD QTKT Hô hấp - Tập 1.1"
	assert "secret" not in src


# ---- AMD-QTKT-01: hệ thống điền sẵn nguyên văn, AI chỉ trả chỗ sửa ----
SRC7 = dict(
	SRC[0], section_no="7", heading=P7.heading, doc_number="3375/QĐ-BYT", doc_title="HD QTKT Hô hấp - Tập 1.1"
)


def test_dien_san_dung_nguyen_van_tung_phan():
	base = d.verbatim_draft(SRC7)
	r = d.build_rows(
		d.parse_draft(d.apply_changes(base, {"changes": []}, SRC7)), [SRC7], "Soạn theo hướng dẫn"
	)
	assert r.rejected == 0 and r.verbatim_flags == ()
	for key, part in d.SOURCE_PART.items():
		if key != "references":
			assert d.parse_draft(base).sections[key]["text"] == d.reflow(P7.parts[part])
	assert base["sections"]["references"]["text"].endswith(
		"3375/QĐ-BYT - HD QTKT Hô hấp - Tập 1.1, quy trình số 7"
	)
	assert [s["step_title"] for s in r.steps][-1].startswith("Kết thúc")
	assert len(r.steps) == 6 and r.steps[-1]["phase"] == "Kết thúc"
	# nối dòng chỉ đổi khoảng trắng: nguyên văn khi bỏ khoảng trắng (DI-08)
	assert all(d._cmp(s["description"]) in d._cmp(P7.parts["steps"]) for s in base["steps"])
	assert "\n" not in base["sections"]["overview"]["text"]
	assert {c[0]["relation"] for c in r.citations.values()} == {FOLLOW}


def test_ai_chi_tra_cho_sua_thanh_khac_biet():
	base = d.verbatim_draft(SRC7)
	data = {
		"changes": [
			{"target": "step:4", "text": "Chọc kim luồn 14G.", "request_excerpt": "dùng kim luồn 14G"},
			{"target": "khong_co", "text": "x"},
		],
		"notes": ["Đã giữ nguyên các phần khác."],
	}
	r = d.build_rows(d.parse_draft(d.apply_changes(base, data, SRC7)), [SRC7], "Khoa dùng kim luồn 14G.")
	c = r.citations[("step", 3)][0]
	assert c["relation"] == DEVIATION and "14G" in c["deviation_reason"]
	assert r.steps[3]["description"] == "Chọc kim luồn 14G."
	assert r.rejected == 0
	assert any("khong_co" in w for w in r.warnings) and any("giữ nguyên" in w for w in r.warnings)
	assert all(r.citations[("step", i)][0]["relation"] == FOLLOW for i in (0, 1, 2, 4, 5))


def test_tach_buoc_6n_cac_bien_the():
	steps = d.split_steps(
		"Vô cảm: gây tê tại chỗ.\n6.1 Bước 1: Xử lý vùng nhận:\n- Rửa.\n6.2. Bước 2:\n- Lấy da ghép.\n6.3 Kết thúc quy trình\n- Bàn giao."
	)
	assert [(t, p) for t, _b, p in steps] == [
		("Vô cảm: gây tê tại chỗ.", "Chuẩn bị"),
		("Xử lý vùng nhận", "Thực hiện"),
		("- Lấy da ghép.", "Thực hiện"),
		("Kết thúc quy trình", "Kết thúc"),
	]
	assert steps[1][1] == "- Rửa." and d.split_steps("") == []


def test_chon_muc_nguon_trung_ten_dich_vu():
	other = dict(SRC7, name="LS-8", heading="CHỌC THÁO DỊCH MÀNG PHỔI")
	assert d.primary_source([SRC7, other], "Chọc tháo  dịch màng phổi")["name"] == "LS-8"
	assert d.primary_source([SRC7, other], "Khác")["name"] == "LS-7"
	assert d.primary_source([dict(SRC7, procedure_parts=None)], "x") is None


def test_noi_dong_pdf_va_chu_thuan():
	assert d.reflow(
		"Chọc tháo dịch màng phổi là kỹ thuật\nnhằm giải phóng.\n- Ý một\ntiếp ý một.\n5.1. Người thực hiện\n- 01 bác sĩ.\na. Thuốc:\nLidocaine"
	) == (
		"Chọc tháo dịch màng phổi là kỹ thuật nhằm giải phóng.\n- Ý một tiếp ý một.\n5.1. Người thực hiện\n"
		"- 01 bác sĩ.\na. Thuốc:\nLidocaine"
	)
	assert d.reflow(
		"1.1. Mục đích của kỹ thuật\nPhát hiện AFB\nbằng nhuộm.\n5.8. Kiểm tra hồ sơ và\nngười bệnh"
	) == ("1.1. Mục đích của kỹ thuật\nPhát hiện AFB bằng nhuộm.\n5.8. Kiểm tra hồ sơ và người bệnh")
	assert d.plain_text("<p>Một</p>\n<b>Hai</b> < 5 cm2") == "Một\nHai < 5 cm2"


LAB_SRC = {
	"name": "LS-VS-1",
	"section_no": "1",
	"heading": "Vi khuẩn nhuộm soi",
	"doc_number": "3376/QĐ-BYT",
	"doc_title": "HD QTKT Vi sinh",
	"procedure_parts": {
		"overview": "Phát hiện vi khuẩn.",
		"preparation": "2.1. Người thực hiện",
		"safety": "- Cấp độ ATSH.",
		"steps": "4.1. Các bước thực hiện\n4.1.1. Xử lý bệnh phẩm.\n4.2. Nhận định kết quả\n- Đọc kết quả.",
		"errors": "- Mẫu không đạt: lấy lại mẫu.",
		"quality": "- Nội kiểm đạt.",
		"references": "1. Bộ Y tế.",
	},
}


def test_mau_xet_nghiem_dien_vao_o_va_tach_buoc_4n():
	assert d.layout_of(LAB_SRC) == d.LAB and d.layout_of({"procedure_parts": P7.parts}) == d.CLINICAL
	base = d.verbatim_draft(LAB_SRC)
	sec = {k: v["text"] for k, v in base["sections"].items()}
	assert sec["cautions"] == "- Cấp độ ATSH."
	assert sec["monitoring"] == "- Mẫu không đạt: lấy lại mẫu.\n" + d.LAB_QUALITY_HEAD + "\n- Nội kiểm đạt."
	assert sec["indications"] == "" and sec["contraindications"] == ""
	assert [s["step_title"] for s in base["steps"]] == ["Các bước thực hiện", "Nhận định kết quả"]
	assert base["steps"][0]["description"] == "4.1.1. Xử lý bệnh phẩm."
	built = d.build_rows(d.parse_draft(base), [LAB_SRC], "")
	assert not built.verbatim_flags
