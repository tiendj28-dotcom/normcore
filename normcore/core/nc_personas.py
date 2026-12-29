"""Vai trên bề mặt /nc ↔ vai trò NC (NORM-114, ASM-NORM114-02, -03). Hàm thuần, không phụ thuộc frappe."""

ADMIN_ROLES = ("Administrator", "System Manager")


def _p(key, label, required, nav, subnav=None):
	out = {"key": key, "label": label, "required": required, "home": nav[0][0], "nav": nav}
	if subnav:
		out["subnav"] = subnav
	return out


PERSONAS = [
	_p(
		"bs",
		"Bác sĩ soạn",
		["NC Clinician", "NC Department Head"],
		[
			["bs.viec", "Dịch vụ của khoa"],
			["bs.moi", "Soạn mới"],
			["bs.soan", "Trình soạn"],
			["bs.ds", "Quy trình"],
			["bs.dm", "Định mức"],
		],
	),
	_p(
		"dd",
		"Điều dưỡng trưởng",
		["NC Clinician", "NC Department Head", "NC Consultant"],
		[["dd.phieu", "Phiếu bấm giờ"], ["dd.kq", "Kết quả bấm giờ"]],
	),
	_p(
		"tk",
		"Trưởng khoa",
		["NC Department Head"],
		[
			["tk.duyet", "Cần quyết định"],
			["tk.dm", "Xác nhận định mức"],
			["tk.rs", "Rà soát"],
			["tk.ss", "So sánh phiên bản"],
			["tk.gt", "Giải trình giá"],
		],
	),
	_p(
		"xn",
		"Kỹ thuật viên trưởng",
		["NC Clinician", "NC Department Head"],
		[
			["xn.ht", "Hệ thống xét nghiệm"],
			["xn.cl", "Kế hoạch chất lượng"],
			["xn.nk", "Ngoại kiểm"],
			["xn.dm", "Định mức một kết quả"],
		],
	),
	_p("hd", "Thư ký hội đồng", ["NC Council Member"], [["hd.td", "Thẩm định"]]),
	_p(
		"gd",
		"Giám đốc",
		["NC Director"],
		[["gd.qd", "Cần quyết định"], ["gd.tq", "Toàn viện"], ["gd.ds", "Quy trình đã ban hành"]],
	),
	_p(
		"tc",
		"Tài chính kế toán",
		["NC Finance"],
		[
			["tc.nay", "Hôm nay"],
			["tc.dv.ts", "Đầu vào"],
			["tc.kh", "Khóa định mức"],
			["tc.tg.kq", "Tính giá"],
			["tc.ds.cp", "Đối soát"],
			["tc.gia.ss", "So sánh và giá"],
		],
		{  # NORM-115 T8: mười màn hình trước chỉ vào được qua Bản đồ
			"Đầu vào": ["tc.dv.ts", "tc.dv.kt", "tc.dv.sl", "tc.dv.cls", "tc.tg.thieu"],
			"Tính giá": ["tc.kh", "tc.tg.kq", "tc.tg.gt", "tc.tg.dn", "tc.tg.ss"],
			"Đối soát": ["tc.ds.cp", "tc.ds.vc"],
			"So sánh và giá": ["tc.gia.tc", "tc.gia.ss", "tc.gia.pa", "tc.gia.xh"],
		},
	),
	_p(
		"nl",
		"Quản lý nguồn lực",
		["NC Resource Manager"],
		[["nl.mh", "Mặt hàng và đơn giá"], ["nl.tb", "Thiết bị và phòng"], ["nl.hs", "Hồ sơ tuân thủ"]],
	),
	_p(
		"vb",
		"Quản lý văn bản",
		["NC Document Controller"],
		[["vb.tv", "Thư viện văn bản"], ["vb.dm", "Danh mục kỹ thuật"], ["vb.ax", "Ánh xạ hướng dẫn"]],
	),
	_p(
		"qt",
		"Quản trị",
		["NC Admin"],
		[
			["qt.vt", "Vai trò và quyền"],
			["qt.nd", "Khoa và người dùng"],
			["qt.xl", "Nhập từ Excel"],
			["qt.mau", "Mẫu định mức"],
			["qt.ai", "AI và mẫu lệnh"],
			["qt.ts", "Tham số vận hành"],
		],
	),
	_p("ks", "Kiểm soát nội bộ", ["NC Auditor"], [["ks.nk", "Nhật ký"], ["ks.gt", "Truy vết một con số"]]),
	_p(
		"tv",
		"Tư vấn triển khai",
		["NC Consultant"],
		[["tv.bg", "Kết quả bấm giờ"], ["tv.gtc", "Giá tham chiếu"], ["tv.thieu", "Dữ liệu còn thiếu"]],
	),
]


def personas_for(roles, is_admin=False):
	"""Các vai mở được: giao `roles` ∩ `required` ≠ ∅; quản trị hệ thống thấy cả 12 (ASM-NORM114-03)."""
	have = set(roles or [])
	return [p for p in PERSONAS if is_admin or have & set(p["required"])]


def is_read_only(roles):
	"""Chỉ giữ NC Auditor trong các vai NC."""
	nc = {r for r in (roles or []) if r.startswith("NC ")}
	return nc == {"NC Auditor"}


def desk_base(major, override=None):
	"""Địa chỉ gốc của Desk để dựng liên kết từ /nc (AMD-NORM115-02 mục 3, G26)."""
	if override:
		return override
	return "/desk" if major >= 16 else "/app"


def persona_cards(personas):
	"""Mỗi vai một thẻ trên màn chọn vai (C13); không lặp khóa."""
	seen, cards = set(), []
	for x in personas:
		if x["key"] in seen:
			continue
		seen.add(x["key"])
		cards.append({"key": x["key"], "label": x["label"], "home": x["home"]})
	return cards
