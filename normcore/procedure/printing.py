"""Ngữ cảnh in quy trình (FR-PROC-010, FR-PROC-011). Thuần Python, dùng chung cho PDF và DOCX."""

import html as _html_lib
from datetime import date, datetime
from decimal import ROUND_HALF_UP, Decimal, InvalidOperation

CLOSED = ("Đã ban hành", "Đã thay thế", "Đã thu hồi")
WATERMARK = "DỰ THẢO"

TEXT_SECTIONS = (
	("Đại cương", "overview"),
	("Chỉ định", "indications"),
	("Chống chỉ định", "contraindications"),
	("Thận trọng", "cautions"),
	("Chuẩn bị", "preparation_notes"),
	("Các bước tiến hành", None),
	("Theo dõi và xử trí tai biến", "monitoring"),
	("Tài liệu tham khảo", "references"),
)
PHASES = ("Chuẩn bị", "Thực hiện", "Theo dõi", "Kết thúc")
SIGNATURE_LABELS = (
	("drafter", "Người soạn"),
	("head", "Trưởng khoa"),
	("council", "Hội đồng chuyên môn"),
	("director", "Giám đốc"),
)

JINJA_MARKERS = ("{%", "{{", "{#")


def has_template_code(html):
	"""True nếu chuỗi còn dấu mở khối Jinja (NORM-95: không in mã template thô)."""
	return bool(html) and any(m in html for m in JINJA_MARKERS)


def facility_header(name, logo_url):
	"""HTML header NormCore: logo (cao tối đa 60px) và tên đơn vị (đậm 14px). Cả hai trống thì trả ''."""
	name = (name or "").strip()
	logo_url = (logo_url or "").strip()
	if not name and not logo_url:
		return ""
	parts = ['<div class="nc-facility" style="margin-bottom:8px">']
	if logo_url:
		parts.append(
			f'<img src="{_html_lib.escape(logo_url, quote=True)}" style="max-height:60px;vertical-align:middle">'
		)
	if name:
		parts.append(f'<span style="font-weight:bold;font-size:14px">{_html_lib.escape(name)}</span>')
	parts.append("</div>")
	return "".join(parts)


def format_date(value):
	"""dd/mm/yyyy (NFR-LOC-001); chấp nhận date, datetime hoặc chuỗi ISO."""
	if not value:
		return ""
	if isinstance(value, str):
		value = datetime.fromisoformat(value[:10])
	if isinstance(value, datetime):
		value = value.date()
	return value.strftime("%d/%m/%Y")


DEFAULT_SEPARATORS = (",", ".")  # (dấu thập phân, dấu nhóm nghìn) theo NFR-LOC-001
MAX_DECIMALS = 3


def separators(decimal_str, group_str):
	"""(thập phân, nhóm). decimal_str rỗng (mẫu '#.###', '#,###') → ',' nếu nhóm là '.', ngược lại '.'."""
	if decimal_str:
		return (decimal_str, group_str)
	return (",", group_str) if group_str == "." else (".", group_str)


def format_number(value, seps=DEFAULT_SEPARATORS, max_decimals=MAX_DECIMALS):
	"""Số in theo cài đặt hệ thống: số nguyên không có phần lẻ ('5', không '5.0'); tối đa max_decimals."""
	if value is None or value == "":
		return ""
	try:
		d = Decimal(str(value))
	except InvalidOperation:
		return str(value)
	if not d.is_finite():
		return str(value)
	d = d.quantize(Decimal(1).scaleb(-max_decimals), rounding=ROUND_HALF_UP)
	neg = d < 0
	text = format(abs(d), "f")
	whole, _, frac = text.partition(".")
	frac = frac.rstrip("0")
	dec_sep, group_sep = seps
	whole = f"{int(whole):,}".replace(",", group_sep)
	out = whole + (dec_sep + frac if frac else "")
	return "-" + out if neg and out.strip("0.,") else out


def print_context(doc, signatures, today=None, number_seps=DEFAULT_SEPARATORS):
	"""Dựng ngữ cảnh in từ dict quy trình. `signatures`: {drafter|head|council|director: {user, date}}."""
	state = doc.get("workflow_state") or "Nháp"
	is_draft = state not in CLOSED
	sigs = signatures or {}
	steps = doc.get("steps") or []
	res_rows = [
		{**r, "quantity_text": format_number(r.get("quantity"), number_seps)}
		for r in (doc.get("resources") or [])
	]
	resources = res_rows
	phases = []
	for ph in PHASES:
		rows = []
		for s in steps:
			if s.get("phase") != ph:
				continue
			rows.append(
				{
					"step_id": s.get("step_id"),
					"title": s.get("step_title") or "",
					"description": s.get("description") or "",
					"minutes": s.get("reference_minutes"),
					"minutes_text": format_number(s.get("reference_minutes"), number_seps),
					"resources": [r for r in res_rows if r.get("step_id") == s.get("step_id")],
				}
			)
		if rows:
			phases.append({"phase": ph, "steps": rows})
	return {
		"title": "QUY TRÌNH KỸ THUẬT",
		"service_name": doc.get("service_name") or doc.get("technical_service") or "",
		"service_code": doc.get("service_code") or "",
		"department": doc.get("department_name") or doc.get("department") or "",
		"number": doc.get("name") or "",
		"version": f"Phiên bản {doc.get('version_no')}",
		"decision_no": doc.get("decision_no") or "",
		"effective_date": format_date(doc.get("effective_date")),
		"state": state,
		"is_draft": is_draft,
		"watermark": WATERMARK if is_draft else "",
		"status_note": state if state in ("Đã thay thế", "Đã thu hồi") else "",
		"sections": [
			{"heading": h, "key": k, "text": (doc.get(k) or "") if k else "", "is_steps": k is None}
			for h, k in TEXT_SECTIONS
		],
		"phases": phases,
		"resources": resources,
		"signatures": [
			{
				"label": label,
				"user": (sigs.get(key) or {}).get("user") or "",
				"date": format_date((sigs.get(key) or {}).get("date")),
			}
			for key, label in SIGNATURE_LABELS
		],
		"printed_on": format_date(today or date.today()),
	}
