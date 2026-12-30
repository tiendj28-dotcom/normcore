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
			["xn.xl", "Nhập Excel"],
		],
	),
	_p("hd", "Hội đồng chuyên môn", ["NC Council Member"], [["hd.td", "Thẩm định"]]),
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
			"Đầu vào": ["tc.dv.ts", "tc.dv.kt", "tc.dv.sl", "tc.dv.cls", "tc.tg.thieu", "tc.xl"],
			"Tính giá": ["tc.kh", "tc.tg.kq", "tc.tg.gt", "tc.tg.dn", "tc.tg.ss"],
			"Đối soát": ["tc.ds.cp", "tc.ds.vc"],
			"So sánh và giá": ["tc.gia.tc", "tc.gia.ss", "tc.gia.pa", "tc.gia.xh"],
		},
	),
	_p(
		"nl",
		"Quản lý nguồn lực",
		["NC Resource Manager"],
		[
			["nl.mh", "Mặt hàng và đơn giá"],
			["nl.tb", "Thiết bị và phòng"],
			["nl.hs", "Hồ sơ tuân thủ"],
			["nl.xl", "Nhập Excel"],
		],
	),
	_p(
		"vb",
		"Quản lý văn bản",
		["NC Document Controller"],
		[
			["vb.tv", "Thư viện văn bản"],
			["vb.dm", "Danh mục kỹ thuật"],
			["vb.ax", "Ánh xạ hướng dẫn"],
			["vb.xl", "Nhập Excel"],
		],
	),
	_p(
		"qt",
		"Quản trị",
		["NC Admin"],
		[
			["qt.vt", "Vai trò và quyền"],
			["qt.nd", "Khoa, người dùng"],
			["qt.dm", "Danh mục"],
			["qt.xl", "Nhập Excel"],
			["qt.mau", "Mẫu định mức"],
			["qt.ai", "AI và mẫu lệnh"],
			["qt.ts", "Tham số"],
		],
	),
	_p("ks", "Kiểm soát nội bộ", ["NC Auditor"], [["ks.nk", "Nhật ký"], ["ks.gt", "Truy vết một con số"]]),
	_p(
		"tv",
		"Tư vấn triển khai",
		["NC Consultant"],
		[["tv.bg", "Kết quả bấm giờ"], ["tv.gtc", "Giá tham chiếu"], ["tv.xl", "Nhập Excel"]],
	),
]


def personas_for(roles, is_admin=False):
	"""Các vai mở được: giao `roles` ∩ `required` ≠ ∅; quản trị hệ thống thấy cả 12 (ASM-NORM114-03)."""
	have = set(roles or [])
	return [p for p in PERSONAS if is_admin or have & set(p["required"])]


# Vai mà NC Admin có quyền ghi theo ma trận data-model mục 4 (mặt hàng, thiết bị, phòng, văn bản, dịch vụ).
ADMIN_EDITABLE = ("qt", "nl", "vb")


def visible_personas(roles, is_admin=False):
	"""Vai hiện trên /nc: vai đang giữ; NC Admin thấy thêm mọi vai còn lại (ASM-NORM115-23). `view_only`: chỉ xem,
	vì NC Admin không có quyền ghi dữ liệu của vai đó. Quyền thật vẫn do máy chủ kiểm ở từng API."""
	own = {p["key"] for p in personas_for(roles, is_admin)}
	if "NC Admin" not in set(roles or []):
		return [{**p, "view_only": False} for p in PERSONAS if p["key"] in own]
	return [{**p, "view_only": p["key"] not in own and p["key"] not in ADMIN_EDITABLE} for p in PERSONAS]


# Màn /nc mà người giữ vai khác vẫn mở được khi Desk cho họ mở trang, báo cáo hoặc loại dữ liệu tương ứng
# (NORM-115 T62, AMD-NORM115-06): (màn, nhãn, loại nguồn, tên nguồn, DocType cần quyền ghi, màn tương đương).
# DocType cần quyền ghi để trống: màn chỉ để xem hoặc tự kiểm quyền từng nút theo máy chủ.
OPEN_SCREENS = (
	("bs.ds", "Quy trình", "DocType", "NC Clinical Procedure", "NC Clinical Procedure", ("gd.ds",)),
	("tk.rs", "Rà soát quy trình", "Page", "review-queue", "NC Clinical Procedure", ()),
	("tk.ss", "So sánh phiên bản quy trình", "Page", "procedure-editor", "", ()),
	("tc.dm", "Bộ định mức", "Page", "norm-grid", "NC Norm Set", ("bs.dm",)),
	("dd.phieu", "Phiếu bấm giờ", "DocType", "NC Time Study", "NC Time Study", ()),
	("dd.kq", "Kết quả bấm giờ", "Report", "NC Time Study Result", "NC Norm Set", ()),
	("xn.ht", "Hệ thống xét nghiệm", "DocType", "NC Test System", "NC Test System", ()),
	("xn.cl", "Kế hoạch chất lượng", "DocType", "NC QC Plan", "NC QC Plan", ()),
	("xn.nk", "Ngoại kiểm", "DocType", "NC EQA Program", "NC EQA Program", ()),
	("qt.mau", "Mẫu định mức", "DocType", "NC Norm Template", "NC Norm Template", ()),
	("nl.mh", "Mặt hàng và đơn giá", "DocType", "NC Item", "NC Item", ()),
	("nl.tb", "Thiết bị và phòng", "DocType", "NC Equipment", "NC Equipment", ()),
	("nl.hs", "Hồ sơ tuân thủ thiết bị", "Report", "NC Compliance Expiry", "NC Equipment Compliance", ()),
	("vb.tv", "Thư viện văn bản", "DocType", "NC Legal Document", "NC Legal Document", ()),
	("vb.dm", "Danh mục kỹ thuật", "DocType", "NC Technical Service", "NC Technical Service", ()),
	("qt.dm", "Danh mục dùng chung", "DocType", "NC Cost Center", "NC Cost Center", ()),
	("tc.dv.ts", "Bộ tham số", "DocType", "NC Costing Parameter Set", "NC Costing Parameter Set", ()),
	("tc.dv.kt", "Số liệu kế toán", "DocType", "NC Accounting Import", "NC Accounting Import", ()),
	("tc.dv.sl", "Sản lượng và phân bổ", "DocType", "NC Service Volume", "NC Service Volume", ()),
	("tc.dv.cls", "Sản lượng cận lâm sàng", "DocType", "NC Test System Volume", "NC Test System Volume", ()),
	("tc.tg.thieu", "Dữ liệu còn thiếu", "Report", "NC Missing Data", "", ()),
	("tc.tg.kq", "Các lần tính giá", "DocType", "NC Costing Run", "NC Costing Run", ()),
	("tc.tg.gt", "Bảng giải trình giá", "DocType", "NC Service Cost", "", ("tk.gt", "ks.gt")),
	("tc.tg.dn", "Phân tích độ nhạy", "Page", "sensitivity", "", ()),
	("tc.tg.ss", "So hai lần tính", "Report", "NC Costing Run Comparison", "", ()),
	("tc.ds.cp", "Đối soát chi phí", "Report", "NC Reconciliation", "NC Reconciliation Line", ()),
	("tc.ds.vc", "Đối soát vật chất", "Report", "NC Physical Reconciliation", "NC Reconciliation Line", ()),
	("tc.gia.tc", "Giá tham chiếu", "DocType", "NC Benchmark Price", "NC Benchmark Price", ("tv.gtc",)),
	("tc.gia.ss", "Bàn so sánh giá", "Page", "price-compare", "", ()),
	("tc.gia.pa", "Phương án giá", "DocType", "NC Price Proposal", "NC Price Proposal", ("gd.pa", "tk.pa")),
	("qt.ai", "AI và mẫu lệnh", "DocType", "NC Prompt Template", "NC Prompt Template", ()),
	("ks.nk", "Nhật ký", "DocType", "NC Audit Event", "", ()),
)


def extra_screens(personas, may_open, may_write):
	"""Màn ngoài các vai đang có mà người dùng mở được. `may_open(loại, tên)`, `may_write(DocType)` do máy chủ kiểm.
	Bỏ màn của vai đã có và màn đã có bản tương đương trong vai đó."""
	have = {p["key"] for p in personas}
	return [
		{"id": sid, "label": label, "read_only": bool(write) and not may_write(write)}
		for sid, label, kind, source, write, same in OPEN_SCREENS
		if not {s.split(".")[0] for s in (sid, *same)} & have and may_open(kind, source)
	]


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
		cards.append(
			{
				"key": x["key"],
				"label": x["label"],
				"home": x["home"],
				"view_only": bool(x.get("view_only")),
			}
		)
	return cards
