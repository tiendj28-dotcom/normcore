"""Kho giá tham chiếu (FEAT-026): logic thuần, không phụ thuộc framework.

FR-BM-004 (đề xuất dịch vụ), FR-BM-005 (chỉ so sánh dòng "Đã xác nhận"),
FR-BM-006 / BR-ADJ-009 (giá hiệu chỉnh), FR-BM-007 (chống trùng).
Giả định: ASM-026-02, 03, 06, 08 (docs/decisions/assumptions/FEAT-026.md).
"""

import re
import unicodedata
from datetime import date, datetime
from decimal import ROUND_HALF_UP, Decimal

STATUS_PROPOSED = "Đề xuất"
STATUS_CONFIRMED = "Đã xác nhận"
STATUS_REJECTED = "Loại bỏ"

# ASM-026-02: False thì mọi dòng mới đều "Đề xuất".
CONFIRM_CODED_ROWS = True
# ASM-026-03: ngưỡng Jaccard tối thiểu để đề xuất dịch vụ.
MATCH_THRESHOLD = 0.5

_NON_WORD = re.compile(r"[^0-9a-z]+")


def normalize_name(text):
	"""Chuẩn hóa tên để so khớp: hoa thường, bỏ dấu, bỏ dấu câu, gộp khoảng trắng."""
	if not text:
		return ""
	s = str(text).casefold().replace("đ", "d")
	s = "".join(c for c in unicodedata.normalize("NFD", s) if unicodedata.category(c) != "Mn")
	return _NON_WORD.sub(" ", s).strip()


def suggest_service(raw_name, services):
	"""Đề xuất mã dịch vụ khớp với tên gốc (không dùng AI). Không khớp: None."""
	raw = normalize_name(raw_name)
	if not raw:
		return None
	raw_words = set(raw.split())
	best_score, best_name = 0.0, None
	for svc in services or []:
		norm = normalize_name(svc.get("service_name"))
		if not norm:
			continue
		if norm == raw:
			score = 1.0
		else:
			words = set(norm.split())
			score = len(raw_words & words) / len(raw_words | words)
		if score < MATCH_THRESHOLD:
			continue
		if score > best_score or (score == best_score and svc["name"] < best_name):
			best_score, best_name = score, svc["name"]
	return best_name


def initial_status(user_service, has_ai_log, keep_status):
	"""Trạng thái ban đầu của dòng mới (ASM-026-02)."""
	if CONFIRM_CODED_ROWS and user_service and not has_ai_log and not keep_status:
		return STATUS_CONFIRMED
	return STATUS_PROPOSED


def _to_date(value):
	if isinstance(value, datetime):
		return value.date()
	if isinstance(value, date):
		return value
	return date.fromisoformat(str(value)[:10])


def month_start(d):
	"""Ngày đầu tháng của `d` (date, datetime hoặc chuỗi ISO)."""
	d = _to_date(d)
	return date(d.year, d.month, 1)


def duplicate_key_matches(a, b):
	"""Hai dòng đã cùng đơn vị: trùng khi cùng loại giá, ngày hiệu lực và cùng dịch vụ (ASM-026-06)."""
	if a.get("facility") != b.get("facility") or a.get("price_category") != b.get("price_category"):
		return False
	if _to_date(a.get("effective_date")) != _to_date(b.get("effective_date")):
		return False
	sa, sb = a.get("technical_service"), b.get("technical_service")
	if sa and sb and sa == sb:
		return True
	na = normalize_name(a.get("service_name_raw"))
	return bool(na) and na == normalize_name(b.get("service_name_raw"))


def find_duplicate(row, candidates):
	"""Tên dòng đầu tiên trong `candidates` trùng với `row` (FR-BM-007); không có: None."""
	for c in candidates or []:
		if c.get("status") == STATUS_REJECTED:
			continue
		if row.get("name") and c.get("name") == row.get("name"):
			continue
		if duplicate_key_matches(row, c):
			return c.get("name")
	return None


def comparable_prices(rows):
	"""FR-BM-005: chỉ giữ dòng "Đã xác nhận", giữ thứ tự."""
	return [r for r in rows if r.get("status") == STATUS_CONFIRMED]


def _valid_index(v):
	return v is not None and v > 0


def adjusted_price(price, index_effective, index_target):
	"""BR-ADJ-009: giá x chỉ số tháng tính giá / chỉ số tháng hiệu lực (ASM-026-08)."""
	if not _valid_index(index_effective) or not _valid_index(index_target):
		raise ValueError("Chỉ số giá phải lớn hơn 0")
	value = Decimal(str(price)) * Decimal(str(index_target)) / Decimal(str(index_effective))
	return value.quantize(Decimal("0.01"), ROUND_HALF_UP)


def adjust(row, cpi_by_month, target_month):
	"""Giá hiệu chỉnh của một dòng; thiếu chỉ số thì không áp dụng và nêu tháng thiếu."""
	eff = month_start(row["effective_date"])
	tgt = month_start(target_month)
	i_eff, i_tgt = cpi_by_month.get(eff), cpi_by_month.get(tgt)
	missing = [m for m, v in ((eff, i_eff), (tgt, i_tgt)) if not _valid_index(v)]
	missing = sorted(set(missing))
	if missing:
		return {"adjusted_price": None, "missing": missing}
	return {
		"adjusted_price": adjusted_price(row["price"], i_eff, i_tgt),
		"index_effective": i_eff,
		"index_target": i_tgt,
		"target_month": tgt,
	}


CPI_LABEL_ADJUSTED = "Đã hiệu chỉnh CPI tháng {month} (chỉ số {index})"
CPI_LABEL_ADJUSTED_MISSING = "; {n} giá thiếu chỉ số giữ giá gốc"
CPI_LABEL_RAW = "Giá gốc, chưa hiệu chỉnh CPI"
CPI_LABEL_MISSING = "Chưa hiệu chỉnh CPI: thiếu chỉ số giá tháng {month}; đang dùng giá gốc"
CPI_LATEST_HINT = ". Tháng gần nhất có chỉ số: {month} (chỉ để tham khảo, không dùng để hiệu chỉnh)"
CPI_NO_INDEX_HINT = ". Chưa có chỉ số giá tháng nào"


def _month_text(d):
	return f"{d.month:02d}/{d.year}"


def _vn_num(value):
	"""Số kiểu Việt: dấu phẩy thập phân, dấu chấm hàng nghìn, bỏ số 0 thừa."""
	text = f"{float(value):,.2f}".rstrip("0").rstrip(".")
	return text.replace(",", "X").replace(".", ",").replace("X", ".")


def cpi_status(cpi_by_month, target_month):
	"""Trạng thái chỉ số tháng tính giá (BR-ADJ-009: thiếu thì không áp dụng, ASM-NORM97-01)."""
	tgt = month_start(target_month)
	index = cpi_by_month.get(tgt)
	available = _valid_index(index)
	latest_month = latest_index = None
	if not available:
		earlier = [m for m, v in cpi_by_month.items() if m < tgt and _valid_index(v)]
		if earlier:
			latest_month = max(earlier)
			latest_index = cpi_by_month[latest_month]
	warning = None
	if not available:
		warning = CPI_LABEL_MISSING.format(month=_month_text(tgt))
		if latest_month:
			warning += CPI_LATEST_HINT.format(month=_month_text(latest_month))
		else:
			warning += CPI_NO_INDEX_HINT
	return {
		"available": available,
		"target_month": tgt,
		"index_target": index if available else None,
		"latest_month": latest_month,
		"latest_index": latest_index,
		"warning": warning,
	}


def cpi_label(status, use_adjusted, adjusted_missing=0):
	"""Nhãn nói rõ đã / chưa hiệu chỉnh CPI và tháng chỉ số đã dùng (ASM-NORM97-02)."""
	if not status["available"]:
		return CPI_LABEL_MISSING.format(month=_month_text(status["target_month"]))
	if not use_adjusted:
		return CPI_LABEL_RAW
	label = CPI_LABEL_ADJUSTED.format(
		month=_month_text(status["target_month"]), index=_vn_num(status["index_target"])
	)
	if adjusted_missing and adjusted_missing > 0:
		label += CPI_LABEL_ADJUSTED_MISSING.format(n=adjusted_missing)
	return label
