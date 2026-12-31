"""Số liệu kế toán (FEAT-016; FR-ACCT-001..006, 009; BR-COST-008; ADR-013).

Module thuần Python: không phụ thuộc framework. Dòng là dict với các khóa `account_code`, `account_name`,
`cost_center`, `amount`, `cost_category`, `is_excluded`, `change_reason`, `changed_by`.
"""

from __future__ import annotations

from decimal import Decimal

from normcore.core.importer import Column, ImportFileError, ImportSet, RowError, parse
from normcore.costing.allowance import LABOR_ONCALL, LABOR_SURGERY

COST_CATEGORIES = (
	"LABOR",
	LABOR_SURGERY,
	LABOR_ONCALL,
	"DRUG_SUPPLY",
	"DEPRECIATION",
	"UTILITY",
	"MANAGEMENT",
	"EXCLUDED",
)
COST_CATEGORY_LABELS = {  # trùng nhãn đang hiện ở màn Bảng ánh xạ tài khoản (views/index.js LEVELS)
	"LABOR": "Nhân công",
	LABOR_SURGERY: "Phụ cấp phẫu thuật, thủ thuật",
	LABOR_ONCALL: "Phụ cấp trực",
	"DRUG_SUPPLY": "Thuốc, vật tư",
	"DEPRECIATION": "Khấu hao",
	"UTILITY": "Điện, nước, tiện ích",
	"MANAGEMENT": "Quản lý chung",
	"EXCLUDED": "Loại trừ",
}
ALLOCATABLE = COST_CATEGORIES[:-1]  # có số kế toán vào giá hoặc đối soát; LABOR_SURGERY chỉ để đối soát
EXCLUDED = "EXCLUDED"
# FR-ACCT-016: khoản nhân công, nguồn kinh phí. Để trống = giá trị đầu.
LABOR_ITEMS = (
	"Lương và khoản khác",
	"Phụ cấp phẫu thuật thủ thuật",
	"Phụ cấp trực",
	"Phụ cấp chống dịch",
)
SALARY, ITEM_SURGERY, ITEM_ONCALL, ITEM_EPIDEMIC = LABOR_ITEMS
FUNDING_SOURCES = ("Nguồn thu", "Ngân sách nhà nước")
OWN_FUND, STATE_FUND = FUNDING_SOURCES
STATE_FUND_REASON = "Ngân sách nhà nước bảo đảm"
REGIMES = ("Hành chính sự nghiệp", "Doanh nghiệp")
DEFAULT_REGIME = REGIMES[0]
STATUS_DRAFT = "Nháp"
STATUS_FINAL = "Đã chốt"
SOURCE_FIELDS = ("account_code", "account_name", "cost_center", "amount", "labor_item", "funding_source")
ASSUMPTION_NOTE = "Giả định — chờ xác nhận (TBD-03)"


# ASM-118: bảng ánh xạ mặc định chế độ Hành chính sự nghiệp (TBD-03). (tiền tố, loại chi phí)
DEFAULT_ACCOUNT_MAPPING = (
	("61111", "LABOR"),
	("61112", "DRUG_SUPPLY"),
	("611122", "UTILITY"),
	("61113", "DEPRECIATION"),
	("61118", "MANAGEMENT"),
	("61121", "LABOR"),
	("61122", "DRUG_SUPPLY"),
	("611222", "UTILITY"),
	("61123", "DEPRECIATION"),
	("61128", "MANAGEMENT"),
	("642", "MANAGEMENT"),
	("811", "EXCLUDED"),
	("821", "EXCLUDED"),
)


# ImportSet không đăng ký: tệp chi phí tạo một bản ghi cha nhiều dòng, không phải upsert danh mục.
ACCOUNTING_LINES = ImportSet(
	key="nc_accounting_import_line",
	label="Dòng số liệu kế toán",
	doctype="NC Accounting Import",
	key_field="account_code",
	columns=(
		Column("account_code", "Mã tài khoản", "Data", required=True, example="61111"),
		Column("account_name", "Tên tài khoản", "Data", example="Tiền lương"),
		Column(
			"cost_center",
			"Mã trung tâm chi phí",
			"Link",
			required=True,
			link_doctype="NC Cost Center",
			example="K01",
		),
		Column("amount", "Số tiền", "Float", required=True, example=700000000),
		Column("labor_item", "Khoản nhân công", "Select", options=LABOR_ITEMS, example=SALARY),
		Column("funding_source", "Nguồn kinh phí", "Select", options=FUNDING_SOURCES, example=OWN_FUND),
	),
)


def parse_lines(content: bytes, filename, cost_center_exists):
	"""Đọc tệp chi phí → (dòng, lỗi dòng). Lỗi mức tệp → ImportFileError.

	Dòng: dict có `source_row` (dòng Excel, chỉ để báo lỗi). Lỗi: list RowError.
	"""
	valid, errors, _ = parse(ACCOUNTING_LINES, content, filename, unique=False)
	file_errors = [e for e in errors if e.row is None or e.row == 1]
	if file_errors:
		raise ImportFileError("; ".join(e.text for e in file_errors))
	lines, errors = [], list(errors)
	label = ACCOUNTING_LINES.column("cost_center").label
	for row, v in valid:
		if not cost_center_exists(v["cost_center"]):
			errors.append(RowError(row, label, f'"{v["cost_center"]}" không tồn tại trong NC Cost Center'))
			continue
		lines.append({**v, "account_code": normalize_account(v["account_code"]), "source_row": row})
	errors.sort(key=lambda e: e.row or 0)
	return lines, errors


def normalize_account(code) -> str:
	"""ASM-120: chuỗi, `61111.0` → `61111`, bỏ khoảng trắng và dấu chấm, chữ in hoa."""
	if code is None:
		return ""
	if isinstance(code, float) and code == int(code):
		code = int(code)
	s = str(code).strip()
	if s.endswith(".0") and s[:-2].isdigit():
		s = s[:-2]
	return "".join(s.split()).replace(".", "").upper()


def match_category(account_code, mappings) -> str | None:
	"""Tiền tố dài nhất của mã tài khoản trong `mappings` {tiền tố: loại}; không khớp → None."""
	code = normalize_account(account_code)
	best = None
	for prefix in mappings:
		p = normalize_account(prefix)
		if p and code.startswith(p) and (best is None or len(p) > len(best)):
			best = prefix
	return mappings[best] if best is not None else None


def labor_category(category, labor_item, funding_source) -> tuple[str | None, bool]:
	"""FR-ACCT-017: (loại chi phí, loại trừ vì ngân sách nhà nước bảo đảm) của dòng có tài khoản loại LABOR.

	Phụ cấp phẫu thuật, thủ thuật nguồn ngân sách giữ `LABOR_SURGERY` để đối soát và đề xuất tỷ lệ."""
	if category != "LABOR":
		return category, False
	if labor_item == ITEM_SURGERY:
		return LABOR_SURGERY, False
	if labor_item == ITEM_ONCALL:
		return LABOR_ONCALL, funding_source == STATE_FUND
	return category, labor_item == ITEM_EPIDEMIC


def surgery_amounts(lines) -> tuple[Decimal, Decimal]:
	"""FR-COST-034: (phần nguồn ngân sách nhà nước, tổng) của các dòng `LABOR_SURGERY` không loại trừ."""
	rows = [x for x in lines if x.get("cost_category") == LABOR_SURGERY and not _excluded(x)]
	state = sum((_dec(x.get("amount")) for x in rows if x.get("funding_source") == STATE_FUND), Decimal(0))
	return state, sum((_dec(x.get("amount")) for x in rows), Decimal(0))


def assign_categories(lines, mappings, keep_manual=False) -> int:
	"""Gán `cost_category`, `is_excluded` theo ánh xạ. Trả số dòng đổi."""
	norm = {normalize_account(k): v for k, v in mappings.items()}
	changed = 0
	for ln in lines:
		if keep_manual and ln.get("changed_by"):
			continue
		cat, state_funded = labor_category(
			match_category(ln.get("account_code"), norm), ln.get("labor_item"), ln.get("funding_source")
		)
		excluded = 1 if cat == EXCLUDED or state_funded else 0
		if (ln.get("cost_category") or None) != cat or int(ln.get("is_excluded") or 0) != excluded:
			changed += 1
		ln["cost_category"] = cat
		ln["is_excluded"] = excluded
		if state_funded:
			ln["change_reason"] = STATE_FUND_REASON
		elif ln.get("change_reason") == STATE_FUND_REASON:
			ln["change_reason"] = None
	return changed


def _dec(v) -> Decimal:
	return Decimal(str(v if v is not None else 0))


def _excluded(ln) -> bool:
	return bool(ln.get("is_excluded")) or ln.get("cost_category") == EXCLUDED


def check_line_changes(before, after) -> list[str]:
	"""Lỗi khi sửa dòng của lần nhập "Nháp" (FR-ACCT-004, ASM-122). Ghép dòng theo vị trí."""
	if len(before) != len(after):
		return ["Dòng chỉ thay đổi bằng cách đọc lại tệp"]
	errors = []
	for i, (b, a) in enumerate(zip(before, after, strict=True), start=1):
		if any(
			(_dec(b.get(f)) != _dec(a.get(f))) if f == "amount" else ((b.get(f) or "") != (a.get(f) or ""))
			for f in SOURCE_FIELDS
		):
			errors.append(f"Dòng {i}: dòng chỉ thay đổi bằng cách đọc lại tệp")
			continue
		b_cat, a_cat = b.get("cost_category") or None, a.get("cost_category") or None
		b_ex, a_ex = int(bool(b.get("is_excluded"))), int(bool(a.get("is_excluded")))
		if a_cat == EXCLUDED and a_cat != b_cat:
			a_ex = 1
		if a_cat == EXCLUDED and not a_ex:
			errors.append(f"Dòng {i}: loại EXCLUDED phải đi cùng loại trừ, chọn loại chi phí khác")
			continue
		if a_cat == b_cat and a_ex == b_ex:
			continue
		reason = (a.get("change_reason") or "").strip()
		if not reason or reason == (b.get("change_reason") or "").strip():
			errors.append(f"Dòng {i}: nhập lý do khi đổi loại chi phí hoặc loại trừ")
	return errors


def unassigned(lines) -> list[dict]:
	"""Dòng không loại trừ mà chưa có loại chi phí (kèm `idx` từ 1)."""
	out = []
	for i, ln in enumerate(lines, start=1):
		if not _excluded(ln) and not ln.get("cost_category"):
			out.append({**ln, "idx": i})
	return out


def finalize_blockers(status, error_count, lines) -> list[str]:
	"""Lý do không chốt được (rỗng = chốt được). FR-ACCT-002, 005."""
	out = []
	if status != STATUS_DRAFT:
		return ["Lần nhập không ở trạng thái Nháp"]
	if error_count and error_count > 0:
		out.append(f"còn {error_count} dòng lỗi khi đọc tệp")
	if not lines:
		out.append("không có dòng nào")
	un = unassigned(lines)
	if un:
		detail = ", ".join(
			f"dòng {u['idx']} (tài khoản {u.get('account_code')}, trung tâm {u.get('cost_center')})"
			for u in un
		)
		out.append(f"{len(un)} dòng chưa có loại chi phí: {detail}")
	return out


def totals(lines) -> list[tuple]:
	"""Tổng theo (trung tâm, loại) bỏ dòng loại trừ; sắp theo trung tâm rồi thứ tự ALLOCATABLE."""
	acc: dict[tuple, Decimal] = {}
	for ln in lines:
		if _excluded(ln) or not ln.get("cost_category"):
			continue
		k = (ln["cost_center"], ln["cost_category"])
		acc[k] = acc.get(k, Decimal(0)) + _dec(ln.get("amount"))
	return [
		(c, cat, v)
		for (c, cat), v in sorted(acc.items(), key=lambda kv: (kv[0][0], ALLOCATABLE.index(kv[0][1])))
	]


def total_amount(lines) -> Decimal:
	"""Tổng mọi dòng (kể cả loại trừ, ASM-123)."""
	return sum((_dec(ln.get("amount")) for ln in lines), Decimal(0))
