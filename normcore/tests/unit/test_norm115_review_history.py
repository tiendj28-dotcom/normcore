"""NORM-115 T04 (TD 4.3; G9, G24, G41, G42): lịch sử trả lại và gửi lại."""

from pathlib import Path

from normcore.core.audit_labels import event_label
from normcore.procedure.approval import return_history


def ev(frm, to, user="u", at="2026-12-01 10:00:00", detail=None):
	return {"from_state": frm, "to_state": to, "user": user, "event_time": at, "detail": detail}


def test_khong_co_su_kien():
	out = return_history([])
	assert out == {"returns": [], "submit_count": 0, "last_return": None}


def test_gui_lan_dau_khong_co_tra_lai():
	out = return_history([ev("Nháp", "Chờ trưởng khoa duyệt")])
	assert out["submit_count"] == 1
	assert out["returns"] == []


def test_hai_lan_tra_lai_dung_cap():
	events = [
		ev("Nháp", "Chờ trưởng khoa duyệt", at="1"),
		ev("Chờ trưởng khoa duyệt", "Nháp", user="head", at="2", detail="thiếu bước"),
		ev("Nháp", "Chờ trưởng khoa duyệt", at="3"),
		ev("Chờ trưởng khoa duyệt", "Chờ hội đồng thẩm định", at="4"),
		ev("Chờ hội đồng thẩm định", "Nháp", user="sec", at="5", detail="sai liều"),
	]
	out = return_history(events)
	assert out["submit_count"] == 2
	assert [r["level"] for r in out["returns"]] == ["trưởng khoa", "hội đồng"]
	assert out["last_return"] == {"level": "hội đồng", "by": "sec", "at": "5", "reason": "sai liều"}


def test_giam_doc_va_bo_qua_chuyen_khac():
	events = [
		ev("Chờ ban hành", "Nháp", user="dir", detail="x"),
		ev("Chờ ban hành", "Đã ban hành"),
	]
	out = return_history(events)
	assert [r["level"] for r in out["returns"]] == ["giám đốc"]
	assert out["submit_count"] == 0


def test_rut_lai_khong_tinh_la_tra_lai():
	events = [
		ev("Nháp", "Chờ trưởng khoa duyệt", at="1"),
		ev("Chờ trưởng khoa duyệt", "Nháp", user="bs", at="2", detail="[Rút lại] gửi nhầm"),
		ev("Nháp", "Chờ trưởng khoa duyệt", at="3"),
	]
	out = return_history(events)
	assert out["returns"] == []
	assert out["submit_count"] == 2
	assert event_label({**events[1], "event_type": "Chuyển trạng thái"}) == "Rút lại"


def test_nut_rut_lai_hien_khi_quy_trinh_chi_doc():
	"""Quy trình chờ duyệt là chỉ đọc nên NcScreen ẩn thanh hành động; nút Rút lại phải được mở riêng."""
	root = Path(__file__).parents[2] / "public" / "js" / "nc_app"
	draft = (root / "views" / "clinical" / "BsDraft.vue").read_text(encoding="utf-8")
	screen = (root / "components" / "NcScreen.vue").read_text(encoding="utf-8")
	assert ':show-act="canRecall"' in draft
	assert "(!readOnly || showAct) && $slots.act" in screen
