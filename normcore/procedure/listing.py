"""Lọc, đếm và phân trang cho "Danh sách quy trình" và "Việc của tôi" (AMD-QTKT-UI-02). Python thuần."""

import unicodedata

DRAFT = "Nháp"
PENDING = ("Chờ trưởng khoa duyệt", "Chờ hội đồng thẩm định", "Chờ ban hành")
PUBLISHED = "Đã ban hành"
CLOSED = ("Đã thay thế", "Đã thu hồi")
PROCEDURE_GROUPS = ("all", "draft", "pending", "published", "review", "closed")
SERVICE_GROUPS = ("all", "none", "draft", "pending", "published")


def fold(text) -> str:
	"""Chữ thường, bỏ dấu, để tìm "noi soi" ra "Nội soi"."""
	plain = unicodedata.normalize("NFD", str(text or "").lower().replace("đ", "d"))
	return "".join(c for c in plain if unicodedata.category(c) != "Mn")


def matches(search, *values) -> bool:
	haystack = fold(" ".join(str(v) for v in values if v))
	return all(word in haystack for word in fold(search).split())


def procedure_groups(row) -> set:
	state = row.get("workflow_state") or DRAFT
	groups = {"all"}
	if state == DRAFT:
		groups.add("draft")
	elif state in PENDING:
		groups.add("pending")
	elif state == PUBLISHED:
		groups.add("published")
		if row.get("needs_review"):
			groups.add("review")
	elif state in CLOSED:
		groups.add("closed")
	return groups


def service_groups(row) -> set:
	"""Nhóm của dịch vụ theo quy trình đại diện; `published` tính cả khi đang soạn bản sửa đổi."""
	groups = {"all"}
	if not row.get("procedure"):
		groups.add("none")
	elif row["state"] == DRAFT:
		groups.add("draft")
	elif row["state"] in PENDING:
		groups.add("pending")
	if row.get("published_version"):
		groups.add("published")
	return groups


def page(rows, group, groups_of, names, start=0, length=50) -> dict:
	"""{rows, total, counts}: đếm mọi nhóm trên `rows`, rồi cắt trang của nhóm đang chọn."""
	if group not in names:
		raise ValueError(group)
	counts = dict.fromkeys(names, 0)
	chosen = []
	for row in rows:
		groups = groups_of(row)
		for name in groups:
			counts[name] += 1
		if group in groups:
			chosen.append(row)
	start = max(int(start or 0), 0)
	length = min(max(int(length or 50), 1), 100)
	return {"rows": chosen[start : start + length], "total": len(chosen), "counts": counts}


def represent(procedures) -> dict:
	"""Quy trình đại diện của một dịch vụ: bản đang soạn hoặc đang duyệt mới nhất, không có thì bản đã ban hành."""
	rows = sorted(procedures, key=lambda r: r.get("version_no") or 0, reverse=True)
	published = next((r for r in rows if r["workflow_state"] == PUBLISHED), None)
	opened = next((r for r in rows if r["workflow_state"] == DRAFT or r["workflow_state"] in PENDING), None)
	pick = opened or published
	return {
		"procedure": pick["name"] if pick else None,
		"state": pick["workflow_state"] if pick else None,
		"version_no": pick["version_no"] if pick else None,
		"published_version": published["version_no"] if published else None,
		"needs_review": bool(published and published.get("needs_review")),
	}
