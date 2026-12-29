"""NORM-115 T06 (G10): nhãn sự kiện từ chối."""

from normcore.core.audit_labels import event_label


def row(frm, to, etype="Chuyển trạng thái"):
	return {"event_type": etype, "from_state": frm, "to_state": to}


def test_tu_choi_ba_cap():
	assert event_label(row("Chờ trưởng khoa duyệt", "Nháp")) == "Từ chối (cấp trưởng khoa)"
	assert event_label(row("Chờ hội đồng thẩm định", "Nháp")) == "Từ chối (cấp hội đồng)"
	assert event_label(row("Chờ ban hành", "Nháp")) == "Từ chối (cấp giám đốc)"


def test_chuyen_binh_thuong_giu_nguyen():
	assert event_label(row("Nháp", "Chờ trưởng khoa duyệt")) == "Chuyển trạng thái"
	assert event_label(row("Chờ ban hành", "Đã ban hành")) == "Chuyển trạng thái"


def test_loai_khac_giu_nguyen():
	assert event_label(row("Chờ ban hành", "Nháp", etype="Sửa nội dung")) == "Sửa nội dung"
