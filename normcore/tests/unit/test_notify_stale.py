"""NORM-101 (ISSUE-08/YC-10): nhận diện thông báo "chờ …" đã cũ (hàm thuần)."""

from normcore.core import notify_stale as ns
from normcore.procedure import approval
from normcore.benchmark import proposal

PROC, PROP = ns.PROCEDURE, ns.PROPOSAL


def test_waiting_state_quy_trinh_cho_ban_hanh():
	assert ns.waiting_state(PROC, "QT-AB-NGO-v1", "QT-AB-NGO-v1: chờ ban hành") == approval.WAIT_PUBLISH


def test_waiting_state_quy_trinh_ba_buoc():
	for s in approval.PENDING_STATES:
		subj = f"QT-1: {s[0].lower()}{s[1:]}"
		assert ns.waiting_state(PROC, "QT-1", subj) == s


def test_waiting_state_nhac_duyet():
	subj = "Nhắc duyệt: QT-1 chờ ở 'Chờ ban hành' từ 01/01/2026"
	assert ns.waiting_state(PROC, "QT-1", subj) == approval.WAIT_PUBLISH
	assert ns.waiting_state(PROC, "QT-1", "Nhắc duyệt: QT-1 chờ ở 'Lạ' từ 01/01/2026") is None
	assert ns.waiting_state(PROC, "QT-1", "Nhắc duyệt: QT-2 chờ ở 'Chờ ban hành' từ x") is None
	assert ns.waiting_state(PROC, "QT-1", "Nhắc duyệt: QT-1 chờ ở 'Chờ ban hành") is None


def test_waiting_state_phuong_an_gia():
	assert ns.waiting_state(PROP, "PAG-2026-105", "PAG-2026-105: chờ khoa xác nhận") == proposal.WAIT_DEPT
	assert ns.waiting_state(PROP, "PAG-2026-105", "PAG-2026-105: chờ phê duyệt") == proposal.WAIT_DIRECTOR


def test_waiting_state_khong_khop():
	assert ns.waiting_state(PROC, "QT-1", "QT-1: đã ban hành") is None
	assert ns.waiting_state(PROC, "QT-1", "QT-2: chờ ban hành") is None
	assert ns.waiting_state(PROC, "QT-1", "QT-1: chờ khác") is None
	assert ns.waiting_state(PROP, "PAG-1", "PAG-1: đã duyệt nội bộ, chờ trình") is None
	assert ns.waiting_state(PROP, "PAG-1", "PAG-1: bị từ chối ở cấp giám đốc — lý do") is None
	assert ns.waiting_state(PROP, "PAG-1", "PAG-1: chờ ban hành") is None
	assert ns.waiting_state("ToDo", "QT-1", "QT-1: chờ ban hành") is None
	assert ns.waiting_state(PROC, "QT-1", None) is None


def test_waiting_state_ten_co_dau_hai_cham_va_gach():
	assert ns.waiting_state(PROC, "A:B-c-v2", "A:B-c-v2: chờ ban hành") == approval.WAIT_PUBLISH


def test_is_stale():
	W = approval.WAIT_PUBLISH
	assert ns.is_stale(None, "x", True) is False
	assert ns.is_stale(W, None, False) is True
	assert ns.is_stale(W, approval.SUPERSEDED, True) is True
	assert ns.is_stale(W, W, True) is False
	D = proposal.WAIT_DEPT
	assert ns.is_stale(D, D, True) is False
	assert ns.is_stale(D, D, True, confirmed_by_user=True) is True
	assert ns.is_stale(W, W, True, confirmed_by_user=True) is False
