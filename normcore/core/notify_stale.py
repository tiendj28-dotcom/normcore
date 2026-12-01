"""NORM-101 (ISSUE-08/YC-10): nhận diện thông báo "chờ …" đã cũ. Thuần Python, không import frappe."""

from __future__ import annotations

from normcore.benchmark import proposal
from normcore.procedure import approval

PROCEDURE = "NC Clinical Procedure"
PROPOSAL = "NC Price Proposal"
DOCTYPES = (PROCEDURE, PROPOSAL)

_REMIND = "Nhắc duyệt: {name} chờ ở '"


def waiting_state(doctype: str, name: str, subject: str | None) -> str | None:
	"""Trạng thái chờ mà thông báo loan báo; None nếu không phải thông báo "chờ …" của luồng duyệt."""
	if not subject:
		return None
	if doctype == PROCEDURE:
		for s in approval.PENDING_STATES:
			if subject == f"{name}: {s[0].lower()}{s[1:]}":
				return s
		prefix = _REMIND.format(name=name)
		if subject.startswith(prefix):
			rest = subject[len(prefix) :]
			end = rest.find("'")
			if end > 0 and rest[:end] in approval.PENDING_STATES:
				return rest[:end]
		return None
	if doctype == PROPOSAL:
		if subject == f"{name}: chờ khoa xác nhận":
			return proposal.WAIT_DEPT
		if subject == f"{name}: chờ phê duyệt":
			return proposal.WAIT_DIRECTOR
	return None


def is_stale(
	waiting: str | None, current_state: str | None, exists: bool, confirmed_by_user: bool = False
) -> bool:
	"""True khi thông báo đã cũ: chứng từ không còn, không còn ở trạng thái chờ, hoặc người nhận
	đã xác nhận phần của mình (phương án giá "Chờ khoa xác nhận")."""
	if waiting is None:
		return False
	if not exists:
		return True
	if current_state != waiting:
		return True
	return waiting == proposal.WAIT_DEPT and confirmed_by_user
