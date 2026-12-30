"""Nhãn hiển thị của sự kiện trong sổ (NORM-115, AMD-NORM115-02 mục 2). Hàm thuần, không phụ thuộc frappe."""

_REJECT_LEVEL = {
	"Chờ trưởng khoa duyệt": "trưởng khoa",
	"Chờ hội đồng thẩm định": "hội đồng",
	"Chờ ban hành": "giám đốc",
}


def event_label(row):
	"""Từ chối quy trình được ghi là "Chuyển trạng thái" (giữ nguyên); gọi tên khi hiển thị."""
	event_type = row.get("event_type")
	if event_type == "Chuyển trạng thái" and row.get("to_state") == "Nháp":
		if (row.get("detail") or "").startswith("[Rút lại]"):  # procedure/approval.py::RECALL_MARK
			return "Rút lại"
		level = _REJECT_LEVEL.get(row.get("from_state"))
		if level:
			return f"Từ chối (cấp {level})"
	return event_type
