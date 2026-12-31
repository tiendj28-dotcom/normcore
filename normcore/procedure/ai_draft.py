"""Đọc kết quả AI soạn dự thảo quy trình và dựng các dòng của bản nháp (FR-AI-002..005, FR-AI-019..021).

Module thuần: không phụ thuộc framework, test bằng pytest không cần site.
"""

import json
import re
import unicodedata
from collections import namedtuple
from html import escape

from normcore.ai import citation

SECTION_KEYS = {
	"overview": "Đại cương",
	"indications": "Chỉ định",
	"contraindications": "Chống chỉ định",
	"cautions": "Thận trọng",
	"preparation_notes": "Chuẩn bị",
	"monitoring": "Theo dõi và xử trí tai biến",
	"references": "Tài liệu tham khảo",
}
PHASES = ("Chuẩn bị", "Thực hiện", "Theo dõi", "Kết thúc")
DEFAULT_PHASE = "Thực hiện"
RESOURCE_TYPES = ("Nhân lực", "Thuốc", "Hóa chất", "Dịch truyền", "Vật tư", "Thiết bị", "Phòng", "Khác")
DEFAULT_RESOURCE_TYPE = "Khác"
LABOR = "Nhân lực"
LABOR_UOM = "phút"
MAX_REASON = 1000

# AMD-QTKT-01: ô của bản nháp ↔ phần của mục hướng dẫn QTKT (FR-LIB-014). Phần 6 (steps) ứng với các bước.
SOURCE_PART = {
	"overview": "overview",
	"indications": "indications",
	"contraindications": "contraindications",
	"cautions": "cautions",
	"preparation_notes": "preparation",
	"monitoring": "monitoring",
	"references": "references",
}
CLINICAL, LAB = "Lâm sàng", "Xét nghiệm"
LAB_QUALITY_HEAD = "6. TIÊU CHUẨN ĐÁNH GIÁ VÀ ĐẢM BẢO CHẤT LƯỢNG"
# Tài liệu tham khảo được thêm dòng căn cứ nên chỉ đòi chứa nguyên văn của nguồn.
CONTAINS_ONLY = frozenset({"references"})

# FR-AI-021: khung theo văn bản QTKT của Bộ khi không có văn bản nguồn; không có nội dung chuyên môn.
SKELETON_SECTIONS = {
	"overview": "",
	"indications": "",
	"contraindications": "",
	"cautions": "",
	"preparation_notes": "5.1. Người thực hiện\n5.2. Thuốc\n5.3. Vật tư, thiết bị y tế\n5.4. Người bệnh\n"
	"5.5. Hồ sơ bệnh án\n5.6. Thời gian thực hiện kỹ thuật:\n5.7. Địa điểm thực hiện kỹ thuật:\n"
	"5.8. Kiểm tra hồ sơ và người bệnh",
	"monitoring": "7.1. Tai biến trong khi thực hiện kỹ thuật\n7.2. Tai biến sau khi thực hiện kỹ thuật\n"
	"7.3. Biến chứng muộn",
	"references": "",
}
# NORM-116 YC-07: không có văn bản hướng dẫn thì hệ thống không viết sẵn nội dung nào; bác sĩ tự soạn.
SKELETON_FINAL_STEP = {
	"phase": "Kết thúc",
	"step_title": "Kết thúc quy trình",
	"description": "[Cần điền] Ghi các việc phải làm khi kết thúc kỹ thuật.",
	"reference_minutes": None,
}

# NORM-115 G31: dịch vụ xét nghiệm không có văn bản nguồn thì khung theo mẫu xét nghiệm, có sẵn bước Thực hiện.
SKELETON_LAB_SECTIONS = {
	"preparation_notes": "2.1. Người thực hiện\n2.2. Phương tiện, hóa chất\n2.3. Mẫu bệnh phẩm\n2.4. Phiếu xét nghiệm",
	"monitoring": "5. NHỮNG SAI SÓT VÀ XỬ TRÍ\n" + LAB_QUALITY_HEAD,
}
SKELETON_LAB_STEPS = (
	{
		"phase": "Thực hiện",
		"step_title": "Tiến hành kỹ thuật",
		"description": "[Cần điền] Ghi từng thao tác kỹ thuật theo thứ tự, mỗi thao tác tách thành một bước.",
		"reference_minutes": None,
	},
	{
		"phase": "Kết thúc",
		"step_title": "Nhận định và trả kết quả",
		"description": "[Cần điền] Ghi cách nhận định kết quả, cách trả kết quả và lưu hồ sơ.",
		"reference_minutes": None,
	},
)
# Bước không có mô tả (AI hoặc văn bản nguồn để trống): đánh dấu để người soạn điền, không lấy tên bước thay.
MISSING_DESCRIPTION = "[Cần điền] Ghi cách thực hiện bước này."
LAB_GROUPS = frozenset({"Hóa sinh", "Miễn dịch", "Huyết học", "Vi sinh", "Giải phẫu bệnh"})

Draft = namedtuple("Draft", ["sections", "steps", "warnings"])
BuildResult = namedtuple(
	"BuildResult",
	[
		"sections",
		"steps",
		"resources",
		"citations",
		"rejected",
		"rejected_reasons",
		"warnings",
		"verbatim_flags",
	],
	defaults=((),),
)


class DraftError(Exception):
	pass


def _cits(value):
	return [c for c in (value or []) if isinstance(c, dict)]


def _number(value):
	if isinstance(value, bool):
		return None
	try:
		return float(value)
	except (TypeError, ValueError):
		return None


def parse_draft(data):
	if not isinstance(data, dict):
		raise DraftError("Kết quả AI không phải đối tượng JSON.")
	errors, warnings = [], []
	raw_sections = data.get("sections")
	raw_steps = data.get("steps")
	if not isinstance(raw_sections, dict):
		errors.append("thiếu 'sections'")
	if not isinstance(raw_steps, list) or not raw_steps:
		errors.append("thiếu 'steps' hoặc 'steps' rỗng")
	if errors:
		raise DraftError("Kết quả AI sai cấu trúc: " + "; ".join(errors) + ".")

	sections = {}
	for key in SECTION_KEYS:
		sec = raw_sections.get(key)
		sec = sec if isinstance(sec, dict) else {}
		sections[key] = {"text": str(sec.get("text") or "").strip(), "citations": _cits(sec.get("citations"))}

	steps = []
	for i, st in enumerate(raw_steps, 1):
		if not isinstance(st, dict) or not str(st.get("step_title") or "").strip():
			errors.append(f"bước {i} thiếu tên hoặc mô tả")
			continue
		if "description" not in st:  # sai cấu trúc, khác với ô mô tả để trống
			errors.append(f"bước {i} thiếu tên hoặc mô tả")
			continue
		if not str(st.get("description") or "").strip():  # N2: không bỏ cả bản nháp vì một bước thiếu mô tả
			st = dict(st, description=MISSING_DESCRIPTION)
			warnings.append(f'Bước {i}: AI chưa ghi mô tả, đã đánh dấu "[Cần điền]"; cần soạn thêm.')
		phase = st.get("phase")
		if phase not in PHASES:
			warnings.append(f"Bước {i}: giai đoạn '{phase}' không hợp lệ, đặt '{DEFAULT_PHASE}'.")
			phase = DEFAULT_PHASE
		minutes = _number(st.get("reference_minutes"))
		if minutes is not None and minutes < 0:
			minutes = None
		resources = []
		for j, r in enumerate(st.get("resources") or [], 1):
			if not isinstance(r, dict):
				continue
			qty = _number(r.get("quantity"))
			if qty is None or qty <= 0:
				warnings.append(f"Bước {i}, nguồn lực {j}: số lượng không hợp lệ, bỏ dòng.")
				continue
			rtype = r.get("resource_type")
			if rtype not in RESOURCE_TYPES:
				warnings.append(
					f"Bước {i}, nguồn lực {j}: loại '{rtype}' không hợp lệ, đặt '{DEFAULT_RESOURCE_TYPE}'."
				)
				rtype = DEFAULT_RESOURCE_TYPE
			head = _number(r.get("headcount"))
			text = str(r.get("resource_text") or "").strip()
			uom = LABOR_UOM if rtype == LABOR else str(r.get("uom") or "").strip()
			if not text or not uom:
				warnings.append(f"Bước {i}, nguồn lực {j}: thiếu tên hoặc đơn vị, bỏ dòng.")
				continue
			resources.append(
				{
					"resource_type": rtype,
					"resource_text": text,
					"quantity": qty,
					"uom": uom,
					"headcount": int(head) if head and head > 0 else None,
				}
			)
		steps.append(
			{
				"phase": phase,
				"step_title": str(st["step_title"]).strip(),
				"description": str(st["description"]).strip(),
				"reference_minutes": minutes,
				"resources": resources,
				"citations": _cits(st.get("citations")),
			}
		)
	if errors:
		raise DraftError("Kết quả AI sai cấu trúc: " + "; ".join(errors) + ".")
	# AMD-QTKT-01: AI ghi chú thay cho từ chối (yêu cầu không khớp dịch vụ hoặc nguồn...)
	notes = data.get("notes")
	for note in notes if isinstance(notes, list) else []:
		note = str(note or "").strip()
		if note:
			warnings.append("AI ghi chú: " + note[:500])
	return Draft(sections, steps, warnings)


def resolve_deviation_reason(excerpt, doctor_request):
	excerpt = (excerpt or "").strip()
	if excerpt and citation.quote_in_text(excerpt, doctor_request or ""):
		return excerpt[:MAX_REASON]
	return (doctor_request or "").strip()[:MAX_REASON]


def _html(text):
	text = (text or "").strip()
	if not text:
		return ""
	return "".join(f"<p>{escape(p.strip())}</p>" for p in text.split("\n") if p.strip())


_TAG = re.compile(r"</?[a-zA-Z][a-zA-Z0-9]*(?:\s[^<>]*)?/?>")
# Dòng mở đoạn mới: gạch đầu dòng, đánh số (5.1., 7.2, 1.), mục chữ (a., b)), hoặc sau dòng kết thúc bằng ":".
_NEW_PARA = re.compile(r"^\s*(?:[-\u2013\u2022+*]|\d+(?:\.\d+)*[.)]?(?=\s)|[a-zđ][.)](?=\s))", re.IGNORECASE)


def plain_text(text):
	"""Chữ thuần cho ô của bản nháp: trình soạn hiện ô bằng ô nhập chữ nên không lưu thẻ HTML."""
	lines = [ln.rstrip() for ln in _TAG.sub("", text or "").splitlines()]
	return "\n".join(lines).strip()


_SUB_HEAD = re.compile(r"^\d+(?:\.\d+)+\.?\s")


def reflow(text):
	"""Nối các dòng bị ngắt giữa câu do xuống dòng của PDF; giữ nguyên chữ (DI-08 so sánh bỏ khoảng trắng).

	"…để tháo dịch" / "màng phổi ra ngoài." thành một dòng; dòng mở bằng "- ", "5.1.", "a." vẫn xuống dòng.
	"""
	out = []
	for ln in (text or "").splitlines():
		ln = ln.strip()
		if not ln:
			continue
		# tiêu đề mục con không dấu câu ("1.1. Mục đích của kỹ thuật") rồi dòng viết hoa: nội dung mới, không nối
		after_head = (
			bool(out) and bool(_SUB_HEAD.match(out[-1])) and out[-1][-1] not in ".;," and ln[0].isupper()
		)
		if out and not _NEW_PARA.match(ln) and not out[-1].endswith(":") and not after_head:
			out[-1] = f"{out[-1]} {ln}"
		else:
			out.append(ln)
	return "\n".join(out)


def _raw_parts(source):
	parts = (source or {}).get("procedure_parts")
	if isinstance(parts, str):
		try:
			parts = json.loads(parts)
		except ValueError:
			return {}
	return parts if isinstance(parts, dict) else {}


def layout_of(source):
	"""Mẫu QTKT của mục nguồn: Xét nghiệm nếu có phần riêng của mẫu xét nghiệm (An toàn, Sai sót, Tiêu chuẩn)."""
	parts = _raw_parts(source)
	return LAB if any(parts.get(k) for k in ("safety", "errors", "quality")) else CLINICAL


def _parts_of(source):
	"""Phần của mục nguồn theo khóa mẫu lâm sàng; mẫu xét nghiệm: An toàn → cautions, Sai sót + Tiêu chuẩn → monitoring."""
	parts = _raw_parts(source)
	if layout_of(source) != LAB:
		return parts
	quality = parts.get("quality") or ""
	monitoring = "\n".join(
		x for x in (parts.get("errors"), LAB_QUALITY_HEAD if quality else "", quality) if x
	)
	return {
		"overview": parts.get("overview") or "",
		"preparation": parts.get("preparation") or "",
		"cautions": parts.get("safety") or "",
		"steps": parts.get("steps") or "",
		"monitoring": monitoring,
		"references": parts.get("references") or "",
	}


def _cmp(text):
	return citation.normalize(text).casefold()


def differs_from_source(target, text, parts):
	"""FR-AI-020: True nếu nội dung của ô hoặc bước không phải nguyên văn phần nguồn tương ứng.

	Ô so bằng sau chuẩn hóa (tài liệu tham khảo: chỉ cần chứa); bước: mô tả phải nằm trong phần "tiến hành".
	Nguồn không có phần tương ứng (văn bản không phải QTKT, hoặc phần bị thiếu) thì không kiểm.
	"""
	if target[0] == "section":
		part = parts.get(SOURCE_PART.get(target[1], "")) or ""
		if not part:
			return False
		got, want = _cmp(text), _cmp(part)
		return want not in got if target[1] in CONTAINS_ONLY else got != want
	part = parts.get("steps") or ""
	if not part:
		return False
	return _cmp(text) not in _cmp(part)


def _target_label(target):
	return SECTION_KEYS[target[1]] if target[0] == "section" else f"Bước {target[1] + 1}"


def build_rows(draft, sources, doctor_request):
	items, order = [], []
	for key in SECTION_KEYS:
		order.append(("section", key))
	for i in range(len(draft.steps)):
		order.append(("step", i))
	for key, sec in draft.sections.items():
		items += [dict(c, target=("section", key)) for c in sec["citations"]]
	for i, st in enumerate(draft.steps):
		items += [dict(c, target=("step", i)) for c in st["citations"]]

	res = citation.check_citations(items, sources)
	by_name = {s.get("name"): s for s in sources or []}
	citations = {t: [] for t in order}
	for it in res.kept:
		src = by_name.get(it["section"], {})
		rel = citation.REL_DEVIATION if it.get("relation") == citation.REL_DEVIATION else citation.REL_FOLLOW
		citations[it["target"]].append(
			{
				"relation": rel,
				"legal_section": it["section"],
				"legal_document": src.get("legal_document") or "",
				"quote": it["quote"],
				"deviation_reason": resolve_deviation_reason(it.get("request_excerpt"), doctor_request)
				if rel == citation.REL_DEVIATION
				else "",
			}
		)
	# FR-AI-019, FR-AI-020: "Theo hướng dẫn" chỉ đứng được khi nội dung là nguyên văn phần nguồn
	flags = []
	for target, rows in citations.items():
		text = (
			draft.sections[target[1]]["text"]
			if target[0] == "section"
			else draft.steps[target[1]]["description"]
		)
		changed = False
		for c in rows:
			if c["relation"] != citation.REL_FOLLOW:
				continue
			if differs_from_source(target, text, _parts_of(by_name.get(c["legal_section"]))):
				c["relation"], c["deviation_reason"], changed = citation.REL_DEVIATION, "", True
		if changed:
			flags.append(_target_label(target))
	warnings = list(draft.warnings) + [
		f'{label}: khác nguyên văn hướng dẫn của Bộ, đã chuyển thành "Khác biệt"; cần điền lý do hoặc khôi phục nguyên văn.'
		for label in flags
	]
	kept_targets = [{"target": t} for t, rows in citations.items() if rows]
	for lab in citation.label_unsupported(order, kept_targets):
		citations[lab["target"]].append({"relation": citation.REL_NONE})

	sections = {k: plain_text(draft.sections[k]["text"]) for k in SECTION_KEYS}
	steps = [
		{
			"phase": s["phase"],
			"step_title": s["step_title"],
			"description": s["description"],
			"reference_minutes": s["reference_minutes"],
			"ai_suggested": 1,
		}
		for s in draft.steps
	]
	resources = [[dict(r, ai_suggested=1) for r in s["resources"]] for s in draft.steps]
	reasons = {}
	for _it, why in res.rejected:
		reasons[why] = reasons.get(why, 0) + 1
	return BuildResult(
		sections, steps, resources, citations, len(res.rejected), reasons, warnings, tuple(flags)
	)


def skeleton_layout(is_paraclinical, cls_group):
	"""Mẫu của khung khi không có văn bản nguồn: nhóm cận lâm sàng là xét nghiệm thì dùng mẫu xét nghiệm (G31)."""
	return LAB if is_paraclinical and cls_group in LAB_GROUPS else CLINICAL


def skeleton_rows(layout=CLINICAL):
	"""FR-AI-021: bản nháp chỉ có khung theo văn bản QTKT của Bộ, mọi ô và bước "Chưa có căn cứ". Không gọi AI."""
	lab = layout == LAB
	texts = SKELETON_LAB_SECTIONS if lab else SKELETON_SECTIONS
	sections = {k: texts.get(k, "") for k in SECTION_KEYS}
	steps = [dict(s, ai_suggested=1) for s in (SKELETON_LAB_STEPS if lab else (SKELETON_FINAL_STEP,))]
	order = [("section", k) for k in SECTION_KEYS] + [("step", i) for i in range(len(steps))]
	citations = {t: [{"relation": citation.REL_NONE}] for t in order}
	return BuildResult(sections, steps, [[] for _ in steps], citations, 0, {}, [])


# ---------------------------------------------------------------------------------------------
# AMD-QTKT-01: hệ thống tự điền nguyên văn từ phần của mục QTKT; AI chỉ trả các chỗ sửa theo yêu cầu.
# Chép cả quy trình qua AI vượt giới hạn token đầu ra (bản nháp bị cắt giữa chừng) và dễ sai chữ.
# ---------------------------------------------------------------------------------------------
# Mục bước "6.n" (mẫu lâm sàng) hoặc "4.n" (mẫu xét nghiệm); mục con "4.1.1" thuộc mô tả của bước.
_STEP_HEAD = re.compile(r"^\s*[46]\.(\d{1,2})\.?(?=\s|$)", re.MULTILINE)
_STEP_TITLE = re.compile(r"^\s*[46]\.\d{1,2}\.?\s*(?:Bước\s*\d+\s*[:.\-]?\s*)?(.*?)\s*:?\s*$", re.IGNORECASE)
MAX_STEP_TITLE = 140


def step_title(text):
	"""Tên bước ngắn, trọn nghĩa (NORM-117 YC-28): câu dài quá ô thì lấy phần trước dấu hai chấm, hoặc cắt ở dấu câu
	hay khoảng trắng gần nhất; không cắt giữa chữ. Mô tả của bước vẫn giữ đủ câu."""
	name = " ".join((text or "").split())
	if len(name) <= MAX_STEP_TITLE:
		return name
	head = name[: MAX_STEP_TITLE - 1]
	lead, colon, _rest = head.partition(": ")
	if colon:
		return lead
	cut = max(head.rfind(mark) for mark in (". ", "; ", ", "))
	return head[:cut] if cut > 0 else head.rsplit(" ", 1)[0] + "…"


_TABLE_HEAD = re.compile(
	r"^\s*(?:Các )?bước\s+Nội dung\s*$", re.IGNORECASE
)  # PDF có lúc ngắt "Các" lên dòng trên
_TABLE_HEAD_TOP = re.compile(r"^\s*Các\s*$", re.IGNORECASE)
_TABLE_ROW = re.compile(r"^\s*(\d{1,2})\s+(\S.*)$")
_SECTION_NO = re.compile(r"^\s*\d+(?:\.\d+)*\.?\s*")


def split_table_rows(chunk):
	"""Đoạn bước có bảng "Các bước | Nội dung" (NORM-115 G48): `(phần mở đầu, [nội dung từng dòng bảng])`.

	Mỗi giá trị là chuỗi con nguyên văn của `chunk` (DI-08). Không có dòng tiêu đề bảng → `None`.
	"""
	lines, pos = [], 0
	for raw in chunk.split("\n"):
		lines.append((pos, pos + len(raw), raw))
		pos += len(raw) + 1
	lines = [
		x
		for i, x in enumerate(lines)
		if not (_TABLE_HEAD_TOP.match(x[2]) and i + 1 < len(lines) and _TABLE_HEAD.match(lines[i + 1][2]))
	]
	heads = [i for i, (_a, _b, raw) in enumerate(lines) if _TABLE_HEAD.match(raw)]
	if not heads:
		return None
	opening = chunk[lines[1][0] : lines[heads[0]][0]].strip() if heads[0] > 1 else ""
	rows, cur = [], None  # cur = [start, end]
	for _a, _b, raw in lines[heads[0] + 1 :]:
		if not raw.strip() or _TABLE_HEAD.match(raw):
			continue
		m = _TABLE_ROW.match(raw)
		if m:
			if cur:
				rows.append(cur)
			cur = [_a + m.start(2), _b]
		elif cur:
			cur[1] = _b
		else:  # dòng đầu bảng mất số thứ tự khi đọc PDF: vẫn giữ nội dung
			cur = [_a, _b]
	if cur:
		rows.append(cur)
	return opening, [chunk[a:b].strip() for a, b in rows]


_OPERATIONS = re.compile(r"^(?:các bước thực hiện|kỹ thuật)\b", re.IGNORECASE)
_BULLET = re.compile(r"^\s*[-\u2013•]\s+(?=\S)")
_LAB_SUB = re.compile(r"^\s*4\.\d+\.\d+\.?(?=\s|$)")
_NOTE = re.compile(r"^\s*(?:lưu ý|chú ý|ghi chú)\b", re.IGNORECASE)
_BULLET_NO = re.compile(r"^Bước\s*\d+\s*[:.\-]\s*", re.IGNORECASE)
_HAS_CONTENT = re.compile(r":\s*\S")
_PREPARE = re.compile(r"^(?:xử lý|lấy|chuẩn bị|thu thập)\b.*(?:bệnh phẩm|mẫu)", re.IGNORECASE)


def _one_line(text):
	return " ".join(text.split())


def split_operations(chunk):
	"""Mục "4.n Các bước thực hiện" liệt kê thao tác bằng gạch đầu dòng (NORM-115 N4): mỗi thao tác một bước
	`(tên, mô tả, giai đoạn)`; mô tả là chuỗi con nguyên văn (DI-08). Dưới hai gạch đầu dòng → `None`.

	Mục con không có gạch đầu dòng là một bước; mục con chỉ dẫn vào danh sách thì đi cùng phần mở đầu hoặc thao tác đầu.
	Câu mới (viết hoa, sau câu đã kết thúc bằng dấu chấm) là một thao tác, trừ dòng "Lưu ý".
	"""
	first, _, rest = chunk.partition("\n")
	title = _STEP_TITLE.match(first).group(1).strip()
	if not _OPERATIONS.match(title) or sum(bool(_BULLET.match(ln)) for ln in rest.split("\n")) < 2:
		return None
	items, pos, ended = [], len(first) + 1, False  # item = [loại, đầu, cuối]
	for raw in rest.split("\n"):
		start, end = pos, pos + len(raw)
		pos = end + 1
		if not raw.strip():
			continue
		if _BULLET.match(raw):
			items.append(["bullet", start + _BULLET.match(raw).end(), end])
		elif _LAB_SUB.match(raw):
			items.append(["sub", start, end])
		elif not items or (
			ended and items[-1][0] != "sub" and raw.strip()[0].isupper() and not _NOTE.match(raw)
		):
			items.append(["text", start, end])
		else:
			items[-1][2] = end
		ended = raw.rstrip().endswith(".")
	out, lead, preparing = [], None, False
	for i, (kind, start, end) in enumerate(items):
		body = chunk[start:end].strip()
		if kind == "sub":
			name = _SECTION_NO.sub("", _one_line(body), count=1).strip()
			preparing = bool(_PREPARE.match(name))
			# mục con có nội dung sau dấu hai chấm là một việc riêng; chỉ có tiêu đề thì dẫn vào danh sách bên dưới
			if i + 1 < len(items) and items[i + 1][0] != "sub" and not _HAS_CONTENT.search(name):
				if out and out[-1][3] == "sub" and len(out) == 1:
					out[0] = (out[0][0], chunk[items[0][1] : end].strip(), out[0][2], "lead")
				else:
					lead = start
				continue
			out.append((name.rstrip(":"), body, "Chuẩn bị" if preparing else DEFAULT_PHASE, kind))
			continue
		name = _BULLET_NO.sub("", _one_line(body))
		if lead is not None:
			body, lead = chunk[lead:end].strip(), None
		out.append((name, body, "Chuẩn bị" if preparing else DEFAULT_PHASE, kind))
	return [(step_title(t), b, p) for t, b, p, _k in out]


TARGET_STEP = re.compile(r"^step:(\d+)$")


def _first_line(text):
	return next((ln.strip() for ln in (text or "").splitlines() if ln.strip()), "")


def split_steps(text):
	"""Phần 6 thành các bước theo mục `6.n`: [(tên, mô tả, giai đoạn)]; mô tả là chuỗi con của phần (DI-08).

	Đoạn trước mục 6.1 (vd "Vô cảm: …") là một bước giai đoạn "Chuẩn bị".
	"""
	text = (text or "").strip()
	if not text:
		return []
	cuts = [m.start() for m in _STEP_HEAD.finditer(text)]
	chunks = []
	if not cuts or cuts[0] > 0:
		head = text[: cuts[0] if cuts else len(text)].strip()
		if head:
			chunks.append((None, head))
	for i, at in enumerate(cuts):
		chunks.append((at, text[at : cuts[i + 1] if i + 1 < len(cuts) else len(text)].strip()))
	out = []
	for at, chunk in chunks:
		first, _, rest = chunk.partition("\n")
		table = split_table_rows(chunk) if at is not None else None
		if table:
			opening, rows = table
			if opening:
				title = _SECTION_NO.sub("", _first_line(opening), count=1).strip()
				out.append((step_title(title) or "Bước", opening, "Chuẩn bị"))
			for row in rows:
				out.append((step_title(row), row, DEFAULT_PHASE))
			continue
		operations = split_operations(chunk) if at is not None else None
		if operations:
			out += operations
			continue
		if at is None:
			title = first.strip().rstrip(":")
			body, phase = chunk, "Chuẩn bị"
		else:
			title = _STEP_TITLE.match(first).group(1).lstrip(" .").rstrip()
			body = rest.strip() or first.strip()
			if not title:
				title = _first_line(rest)
			low = title.casefold()
			phase = (
				"Kết thúc"
				if "kết thúc" in low or low.startswith("trả kết quả")
				else ("Chuẩn bị" if low.startswith("vô cảm") else DEFAULT_PHASE)
			)
		out.append((step_title(title) or "Bước", body, phase))
	return out


def _norm(s):
	return " ".join(unicodedata.normalize("NFC", s or "").split()).casefold()


def primary_source(sources, service_name=""):
	"""Mục nguồn có phần QTKT dùng để điền sẵn: ưu tiên mục trùng tên dịch vụ, rồi mục đầu tiên có phần."""
	with_parts = [s for s in sources or [] if _parts_of(s)]
	exact = [s for s in with_parts if _norm(s.get("heading")) == _norm(service_name)]
	return (exact or with_parts or [None])[0]


def basis_line(src):
	"""Dòng căn cứ thêm vào tài liệu tham khảo: "<số hiệu> - <tên văn bản>, quy trình số <n>"."""
	head = " - ".join(x for x in (src.get("doc_number"), src.get("doc_title")) if x)
	return f"{head}, quy trình số {src.get('section_no')}" if head else ""


def verbatim_draft(src):
	"""Bản nháp dạng kết quả AI, chép nguyên văn từ phần của mục nguồn; mọi ô và bước "Theo hướng dẫn"."""
	parts = _parts_of(src)

	def cit(text):
		return [{"section": src["name"], "quote": _first_line(text), "relation": "Theo hướng dẫn"}]

	sections = {}
	for key in SECTION_KEYS:
		text = reflow(parts.get(SOURCE_PART[key]))
		if key == "references" and basis_line(src):
			text = "\n".join(x for x in (text, basis_line(src)) if x)
		sections[key] = {"text": text, "citations": cit(parts.get(SOURCE_PART[key])) if text else []}
	steps = [
		{
			"phase": phase,
			"step_title": title,
			"description": reflow(body),
			"reference_minutes": None,
			"resources": [],
			"citations": cit(body),
		}
		for title, body, phase in split_steps(parts.get("steps"))
	]
	if not steps:
		steps = [dict(SKELETON_FINAL_STEP, resources=[], citations=[])]
	return {"sections": sections, "steps": steps}


def apply_changes(base, data, src):
	"""Gộp các chỗ sửa AI trả (`changes`) vào bản điền sẵn. Chỗ sửa là "Khác biệt", lý do lấy từ yêu cầu."""
	merged = json.loads(json.dumps(base, ensure_ascii=False))
	raw_notes, changes = data.get("notes"), data.get("changes")
	notes = [str(n) for n in raw_notes if n] if isinstance(raw_notes, list) else []
	for ch in changes if isinstance(changes, list) else []:
		if not isinstance(ch, dict) or not str(ch.get("text") or "").strip():
			continue
		target = str(ch.get("target") or "").strip()
		m = TARGET_STEP.match(target)
		if target in SECTION_KEYS:
			cell, part = merged["sections"][target], (_parts_of(src).get(SOURCE_PART[target]) or "")
		elif m and 1 <= int(m.group(1)) <= len(merged["steps"]):
			cell = merged["steps"][int(m.group(1)) - 1]
			part = cell["description"]
			if str(ch.get("step_title") or "").strip():
				cell["step_title"] = step_title(str(ch["step_title"]))
		else:
			notes.append(f"Bỏ chỗ sửa không rõ ô '{target}'.")
			continue
		cell["description" if m else "text"] = str(ch["text"]).strip()
		cell["citations"] = [
			{
				"section": src["name"],
				"quote": _first_line(part) or _first_line(src.get("plain_text")),
				"relation": "Khác biệt",
				"request_excerpt": str(ch.get("request_excerpt") or ""),
			}
		]
	merged["notes"] = notes
	return merged


def request_variables(doctor_request, service, current, base_steps=None):
	return {
		"doctor_request": doctor_request,
		"service": {"service_code": service.get("service_code"), "service_name": service.get("service_name")},
		"current_procedure": current,
		"phases": list(PHASES),
		"resource_types": list(RESOURCE_TYPES),
		"section_keys": list(SECTION_KEYS),
		"section_source_parts": dict(SOURCE_PART),
		# AMD-QTKT-01: các bước đã điền sẵn từ nguồn, để AI chỉ ra chỗ sửa theo `step:<n>`
		"prefilled_steps": list(base_steps or []),
	}
