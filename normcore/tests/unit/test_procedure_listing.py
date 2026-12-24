"""AMD-QTKT-UI-02: lọc, đếm, phân trang của danh sách quy trình và dịch vụ."""

from normcore.procedure import listing as ls


def _p(name, state, version=1, review=0):
	return {"name": name, "workflow_state": state, "version_no": version, "needs_review": review}


ROWS = [
	_p("a", "Nháp"),
	_p("b", "Chờ ban hành"),
	_p("c", "Đã ban hành", review=1),
	_p("d", "Đã ban hành"),
	_p("e", "Đã thay thế", review=1),
	_p("f", "Đã thu hồi"),
]


def test_tim_khong_dau_moi_tu():
	assert ls.matches("noi  DUONG", "TH-01", "Nội soi đường tiêu hóa")
	assert not ls.matches("noi tim", "TH-01", "Nội soi đường tiêu hóa")
	assert ls.matches("", None)


def test_dem_theo_nhom_va_loc():
	out = ls.page(ROWS, "published", ls.procedure_groups, ls.PROCEDURE_GROUPS)
	assert out["counts"] == {"all": 6, "draft": 1, "pending": 1, "published": 2, "review": 1, "closed": 2}
	assert [r["name"] for r in out["rows"]] == ["c", "d"] and out["total"] == 2


def test_phan_trang_va_nhom_la():
	out = ls.page(ROWS, "all", ls.procedure_groups, ls.PROCEDURE_GROUPS, "4", 3)
	assert [r["name"] for r in out["rows"]] == ["e", "f"] and out["total"] == 6
	try:
		ls.page(ROWS, "khac", ls.procedure_groups, ls.PROCEDURE_GROUPS)
	except ValueError:
		return
	raise AssertionError("Nhóm lạ phải bị từ chối")


def test_quy_trinh_dai_dien_uu_tien_ban_dang_mo():
	pick = ls.represent([_p("v1", "Đã ban hành", 1, 1), _p("v2", "Nháp", 2)])
	assert (pick["procedure"], pick["published_version"], pick["needs_review"]) == ("v2", 1, True)
	assert ls.service_groups(pick) == {"all", "draft", "published"}


def test_dich_vu_chi_con_ban_thu_hoi_la_chua_co_quy_trinh():
	pick = ls.represent([_p("v1", "Đã thu hồi")])
	assert pick["procedure"] is None and ls.service_groups(pick) == {"all", "none"}
