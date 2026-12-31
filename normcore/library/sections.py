"""Tách mục từ các trang (FR-LIB-003, FR-LIB-014, ASM-020-04, AMD-QTKT-01). Hàm thuần.

Luật tách nằm trọn trong mô-đun này để đổi được khi thử với văn bản thật (TBD-09).

Văn bản hướng dẫn QTKT của Bộ Y tế (loạt 2025-2026 và loạt cũ) có dạng:

    7. CHỌC RỬA MÀNG PHỔI DƯỚI HƯỚNG DẪN CỦA SIÊU ÂM     <- đầu quy trình (tên có thể dài 2-3 dòng)
    1. ĐẠI CƯƠNG                                          <- phần (loạt cũ dùng số La Mã: I. ĐẠI CƯƠNG)
    ...
    7. THEO DÕI VÀ XỬ TRÍ TAI BIẾN
    TÀI LIỆU THAM KHẢO

Khi văn bản có dòng phần "ĐẠI CƯƠNG" (chế độ chặt), dòng `<số>. <TÊN IN HOA>` chỉ là đầu quy trình khi ngay sau
nó (sau các dòng in hoa nối tiếp của tên) là dòng "ĐẠI CƯƠNG". Nhờ vậy các dòng `1.`-`7.` bên trong và dòng mục
lục (chấm dẫn, số trang) không mở quy trình mới. Văn bản không có dòng "ĐẠI CƯƠNG" giữ luật cũ.

Tên không có số ở đầu dòng (AMD-QTKT-02): QĐ 782/2016 để số một mình trên dòng riêng, QĐ 375/2026 không đánh số.
Khi một dòng "ĐẠI CƯƠNG" không thuộc quy trình nào đã nhận ra, tên được đọc ngược từ các dòng ngay trước nó.
"""

import re
import unicodedata
from dataclasses import dataclass, field

from normcore.library.extract import ExtractionError

HEADING_MAX = 140
RUNNING_MIN_PAGES = 20  # tiêu đề chạy đầu trang: cùng một dòng ở ít nhất chừng này trang liên tiếp
TITLE_LOOKAHEAD = 4  # số dòng khác rỗng tối đa từ tên quy trình tới dòng "ĐẠI CƯƠNG"

PART_KEYS = (
	"overview",
	"indications",
	"contraindications",
	"cautions",
	"preparation",
	"steps",
	"monitoring",
	"references",
)
# Mẫu đề cương QTKT xét nghiệm (QĐ 3376/QĐ-BYT 2023; HD QTKT Vi sinh 2025): 1. ĐẠI CƯƠNG, 2. CHUẨN BỊ,
# 3. AN TOÀN, 4. CÁC BƯỚC TIẾN HÀNH (4.1-4.3), 5. NHỮNG SAI SÓT VÀ XỬ TRÍ,
# 6. TIÊU CHUẨN ĐÁNH GIÁ VÀ ĐẢM BẢO CHẤT LƯỢNG, TÀI LIỆU THAM KHẢO. Không có chỉ định, chống chỉ định.
LAB_PART_KEYS = ("overview", "preparation", "safety", "steps", "errors", "quality", "references")
LAB_ONLY = frozenset({"safety", "errors", "quality"})
# Thứ tự kiểm quan trọng: "CHỐNG CHỈ ĐỊNH" trước "CHỈ ĐỊNH".
_PART_WORDS = (
	# "CHỐNG CHỈ DỊNH" (gõ sai) và "CHỐNG CHỈ" (tiêu đề bị ngắt dòng) gặp trong tập Tạo hình - Thẩm mỹ
	("contraindications", ("CHỐNG CHỈ ĐỊNH", "CHỐNG CHỈ DỊNH", "CHỐNG CHỈ")),
	("indications", ("CHỈ ĐỊNH",)),
	("overview", ("ĐẠI CƯƠNG", "ĐỊNH NGHĨA")),
	("cautions", ("THẬN TRỌNG",)),
	("preparation", ("CHUẨN BỊ",)),
	("steps", ("TIẾN HÀNH", "CÁC BƯỚC", "BƯỚC TIẾN HÀNH")),
	("monitoring", ("THEO DÕI", "TAI BIẾN")),
	("safety", ("AN TOÀN",)),
	("errors", ("NHỮNG SAI SÓT", "SAI SÓT")),
	("quality", ("TIÊU CHUẨN ĐÁNH GIÁ",)),
)

_QTKT = re.compile(r"^\s*(\d{1,4})\s*[.)]\s+(.+?)\s*$")
# Tiêu đề là "Điều N." hoặc "Điều N:", hoặc dòng chỉ có "Điều N". Có chữ theo sau mà không có dấu là câu dẫn chiếu
# bị xuống dòng ("…điểm b khoản 1 / Điều 3 Nghị định này…"), không phải tiêu đề (NORM-116 YC-09).
_DIEU = re.compile(r"^\s*Điều\s+(\d+[a-zđ]?)(?:\s*[.:]\s*(.*?))?\s*$", re.IGNORECASE)
# Cho phép gạch đầu dòng trước số ("- 6.TIẾN HÀNH QUY TRÌNH KỸ THUẬT").
_PART_HEAD = re.compile(r"^\s*(?:[-\u2013\u2022]\s*)?(\d{1,2}|[IVX]{1,4})\s*[.)]\s*(\S.*?)\s*$")
# Biến thể trong QĐ 782/2016: "I-ĐẠI CƯƠNG", ".I-ĐẠI CƯƠNG", "I..ĐẠI CƯƠNG"; chỉ nhận với số La Mã.
_ROMAN_HEAD = re.compile(r"^\s*(?:\.\s*)?([IVX]{1,4})\s*[.)\-\u2013]+\s*(\S.*?)\s*$")
_BARE_STEPS = re.compile(r"^\s*CÁC BƯỚC TIẾN HÀNH\s*:?\s*$")
# Số phần theo mẫu của Bộ: tiêu đề viết thường chỉ nhận khi đúng số ("6. Tiến hành quy trình kỹ thuật").
_PART_NO = {
	"overview": "1",
	"indications": "2",
	"contraindications": "3",
	"cautions": "4",
	"preparation": "5",
	"steps": "6",
	"monitoring": "7",
	"safety": "3",
	"errors": "5",
	"quality": "6",
}
# Tên quy trình ở chế độ chặt: chấp nhận thiếu khoảng trắng sau dấu chấm ("34.PHẪU THUẬT …").
_STRICT_TITLE = re.compile(r"^\s*(\d{1,4})\s*[.)]\s*(\S.*?)\s*$")
# tên quy trình thiếu dấu chấm sau số ("178 PHẪU THUẬT TẠO HÌNH …")
_BARE_TITLE = re.compile(r"^\s*(\d{1,4})\s*[.)]?\s+(\S.*?)\s*$")
_REFS = re.compile(r"^\s*TÀI LIỆU THAM KHẢO\s*:?\s*$")
_TOC = re.compile(r"(\.{4,}|…{2,}|(\.\s){4,})\s*\d*\s*$")
_SIGNATURE = re.compile(r"_\d{1,2}/\d{1,2}/\d{4}\s+\d{1,2}:\d{2}(:\d{2})?\s*$")
_PAGE_ONLY = re.compile(r"^\s*\d{1,4}\s*$")
# Phần con trong một quy trình có "ĐẠI CƯƠNG" riêng: "II. HẠ KALI MÁU" (QĐ 1920/2026)
_SUB_TITLE = re.compile(r"^\s*[IVX]{1,4}\s*[.)]\s*\S")
# Ƣ/ƣ (U+01A2, U+01A3) là lỗi mã phông của Ư/ư trong một số PDF cũ (QĐ 782/2016)
_FONT_FIX = str.maketrans({"\u01a2": "Ư", "\u01a3": "ư"})


@dataclass
class Section:
	section_no: str
	heading: str
	page_from: int | None
	page_to: int | None
	plain_text: str
	parts: dict | None = field(default=None)

	@property
	def missing_parts(self):
		if self.parts is None:
			return []
		return [k for k in layout_keys(self.parts) if not self.parts.get(k)]


def layout_keys(parts):
	"""Các phần theo mẫu của mục: mẫu xét nghiệm nếu có phần riêng của nó (An toàn, Sai sót, Tiêu chuẩn)."""
	return LAB_PART_KEYS if any(parts.get(k) for k in LAB_ONLY) else PART_KEYS


def _nfc(text):
	return unicodedata.normalize("NFC", (text or "").translate(_FONT_FIX))


def _is_upper_title(text):
	letters = [c for c in text if c.isalpha()]
	if len(letters) < 3:
		return False
	return sum(1 for c in letters if c.isupper()) / len(letters) >= 0.8


def part_of(line):
	"""Khóa phần nếu dòng là tiêu đề phần của một quy trình (1. ĐẠI CƯƠNG, II. CHỈ ĐỊNH, TÀI LIỆU THAM KHẢO…)."""
	line = _nfc(line)
	if _REFS.match(line.upper()):
		return "references"
	if _BARE_STEPS.match(line):
		return "steps"
	m = _ROMAN_HEAD.match(line) or _PART_HEAD.match(line)
	if not m:
		return None
	upper = _is_upper_title(m.group(2))
	title = " ".join(m.group(2).split()).upper()
	for key, words in _PART_WORDS:
		if any(title.startswith(w) for w in words):
			if upper:
				return key
			# viết thường: đúng số phần và là dòng tiêu đề ngắn, không phải câu nội dung ("7. Theo dõi mạch, huyết áp…")
			short = len(title.rstrip(":").split()) <= 7 and not re.search(r"[,;]", title)
			# loạt cũ đánh số La Mã theo thứ tự khác: "V. Các bước tiến hành"
			numbered = m.group(1) == _PART_NO[key] or not m.group(1).isdigit()
			return key if numbered and short else None
	return None


def _match_heading(line, guideline):
	if guideline:
		m = _QTKT.match(line)
		if m and _is_upper_title(m.group(2)) and not _TOC.search(line):
			return m.group(1), " ".join(m.group(2).split())
		return None
	m = _DIEU.match(line)
	if m:
		no = f"Điều {m.group(1)}"
		return no, (" ".join((m.group(2) or "").split()) or no)
	return None


def _page_no(p):
	return getattr(p, "number", None)


def _is_noise(line):
	"""Dòng không thuộc nội dung văn bản QTKT: chữ ký số lặp ở chân trang, dòng chỉ có số trang."""
	return bool(_SIGNATURE.search(line) or _PAGE_ONLY.match(line))


def _strict_title(lines, i):
	"""Chế độ chặt: (số, tên đã ghép) nếu dòng i là đầu quy trình, ngược lại None.

	Dòng i phải là `<số>. <TÊN IN HOA>`; các dòng khác rỗng ngay sau chỉ được là phần nối tiếp của tên,
	cho tới dòng "ĐẠI CƯƠNG". Dòng phần "1. ĐẠI CƯƠNG" hay dòng mục lục không có "ĐẠI CƯƠNG" theo sau nên bị loại;
	tên kỹ thuật trùng từ khóa phần (vd "THEO DÕI ĐIỆN TIM 24 GIỜ") vẫn nhận được.
	"""
	line = lines[i][1]
	m = _STRICT_TITLE.match(line)
	if not m:
		m = _BARE_TITLE.match(line)
		if m and not _is_upper_title(m.group(2)):
			m = None
	if not m or _TOC.search(line):
		return None
	# tên viết thường (mẫu xét nghiệm: "3. Vi khuẩn nuôi cấy và định danh") chỉ nhận khi dòng kế là "ĐẠI CƯƠNG"
	upper = _is_upper_title(m.group(2))
	if not upper and not re.search(r"[A-Za-zÀ-ỹĐđ]", m.group(2)):
		return None
	if not upper and re.match(r"\d", m.group(2)):  # mục con "7.3. Biến chứng muộn", không phải tên
		return None
	h = (m.group(1), " ".join(m.group(2).split()))
	seen, extra, j = 0, [], i + 1
	while j < len(lines) and seen < TITLE_LOOKAHEAD:
		ln = lines[j][1]
		j += 1
		if not ln.strip():
			continue
		seen += 1
		key = part_of(ln)
		if key == "overview":
			return h[0], " ".join([h[1], *extra])
		# dòng nối tiếp của tên có thể có chữ thường trong ngoặc: "QUA MẶT NẠ THANH QUẢN (Không hoặc có sinh thiết)"
		if key or _STRICT_TITLE.match(ln) or _TOC.search(ln):
			return None
		if not upper:
			bare = _BARE_TITLE.match(ln)
			if bare and _is_upper_title(bare.group(2)):
				# dòng i là dòng thường (vd tài liệu tham khảo), tên thật ở dòng này: để dòng này tự mở quy trình
				return None
			# tối đa 2 dòng; dòng in hoa đủ dài sau nó mới là tên thật (mã "QTKT VS.28.260" thì không)
			if seen > 2 or (_is_upper_title(ln) and len(ln.split()) >= 4):
				return None
		elif part_of(line) and not _is_upper_title(ln) and "(" not in ln:
			# "2. CHUẨN BỊ" rồi tới nội dung thường: là phần ngắn của quy trình trước, không phải tên
			return None
		extra.append(" ".join(ln.split()))
	return None


def _running_headers(pages):
	"""Dòng chữ đầu trang lặp lại ở nhiều trang (vd "500 QUY TRÌNH KỸ THUẬT GÂY MÊ HỒI SỨC")."""
	out, previous, run = set(), None, 0
	for p in pages:
		ln = next((x.strip() for x in _nfc(p.text).splitlines() if x.strip() and not _is_noise(x)), None)
		run = run + 1 if ln and ln == previous else 1
		previous = ln
		if run >= RUNNING_MIN_PAGES and len(ln.split()) >= 4:  # "STT" ở đầu trang danh mục thì giữ
			out.add(ln)
	return frozenset(out)


def _title_before(lines, k):
	"""Tên không đánh số ngay trước dòng "ĐẠI CƯƠNG" thứ k: (chỉ số dòng đầu của tên, tên) hoặc None."""
	page, rows = lines[k][0], []  # rows: các dòng khác rỗng cùng trang, từ dưới lên
	j = k - 1
	while j >= 0 and lines[j][0] == page and len(rows) <= TITLE_LOOKAHEAD:
		if lines[j][1].strip():
			rows.append(j)
		j -= 1
	if not rows and page is not None:
		# tên nằm cuối trang trước, "ĐẠI CƯƠNG" mở đầu trang này: chỉ nhận dòng in hoa
		while j >= 0 and lines[j][0] == page - 1 and len(rows) < TITLE_LOOKAHEAD:
			if lines[j][1].strip():
				rows.append(j)
			j -= 1
		page = None
	taken = []
	for j in rows[:TITLE_LOOKAHEAD]:
		ln = lines[j][1]
		if part_of(ln) or _TOC.search(ln) or not _is_upper_title(ln):
			break
		taken.append(j)
		if _SUB_TITLE.match(ln):
			break
	if not taken and page is not None and 0 < len(rows) <= 3:
		# tên viết thường: chỉ nhận khi là những dòng đầu tiên của trang
		if not any(part_of(lines[j][1]) or _TOC.search(lines[j][1]) for j in rows):
			taken = rows
	if not taken:
		return None
	return taken[-1], " ".join(" ".join(lines[j][1].split()) for j in reversed(taken))


def _strict_starts(lines, own_number):
	"""{chỉ số dòng: (số, tên)} của mọi quy trình ở chế độ chặt.

	`own_number`: {chỉ số dòng: số đứng một mình ngay trước dòng đó}. Số này có thể là số trang nên chỉ dùng khi
	nối tiếp số của quy trình trước; không thì đánh số tiếp theo thứ tự.
	"""
	starts, last, open_title, title = {}, 0, False, ""
	for i, (_page, ln) in enumerate(lines):
		if not ln.strip():
			continue
		h = _strict_title(lines, i)
		if h:
			starts[i], last, open_title, title = h, int(h[0]), True, h[1]
			continue
		if part_of(ln) != "overview":
			continue
		if open_title:
			open_title = False
			continue
		found = _title_before(lines, i)
		if not found:
			continue
		at, name = found
		if _SUB_TITLE.match(name):
			if title:  # phần con của quy trình đang mở: cùng số, `split_sections` thêm hậu tố -2
				base = re.sub(r"\s+[IVX]{1,4}\s*[.)]\s.*$", "", title)
				starts[at] = (str(last), f"{base} {name}")
			continue
		n = own_number.get(at)
		last = n if n and last < n <= last + 3 else last + 1
		starts[at], title = (str(last), name), name
	return starts


def _split_parts(rows):
	"""Chia dòng của một quy trình thành các phần; mỗi phần là đoạn liền nhau, không gồm dòng tiêu đề phần.

	Nhờ liền nhau nên văn bản của phần luôn là chuỗi con của văn bản thuần của mục (DI-08).
	"""
	parts = dict.fromkeys(dict.fromkeys(PART_KEYS + LAB_PART_KEYS), "")
	current, buf = None, []

	def flush():
		if current and not parts[current]:
			text = "\n".join(buf).strip()
			if current == "contraindications":  # phần đuôi của tiêu đề bị ngắt dòng: "3.CHỐNG CHỈ" / "ĐỊNH"
				text = re.sub(r"^ĐỊNH\s*:?\s*(\n|$)", "", text).strip()
			parts[current] = text

	for _page, ln in rows:
		key = part_of(ln)
		if key and key != current:
			flush()
			current, buf = key, []
			continue
		if current:
			buf.append(ln)
	flush()
	return {k: parts[k] for k in layout_keys(parts)}


def split_sections(pages, is_procedure_guideline):
	guideline = bool(is_procedure_guideline)
	running = _running_headers(pages) if guideline else frozenset()
	lines = []  # (số trang, dòng)
	own_number, alone = {}, None
	for p in pages:
		for ln in _nfc(p.text).splitlines():
			if guideline and _is_noise(ln):
				if _PAGE_ONLY.match(ln):
					alone = int(ln)
				continue
			if ln.strip() in running:
				continue
			if alone is not None and ln.strip():
				own_number[len(lines)], alone = alone, None
			lines.append((_page_no(p), ln.rstrip()))

	strict = guideline and any(part_of(ln) == "overview" for _, ln in lines)
	starts = _strict_starts(lines, own_number) if strict else {}

	groups = []  # [no, heading, [(page, line)]]
	for i, (page, ln) in enumerate(lines):
		h = None
		if ln.strip():
			h = starts.get(i) if strict else _match_heading(ln, guideline)
		if h:
			groups.append([h[0], h[1], [(page, ln)]])
		elif groups:
			groups[-1][2].append((page, ln))
		elif ln.strip():
			groups.append(["0", "Phần mở đầu", [(page, ln)]])
	has_heading = any(g[0] != "0" or g[1] != "Phần mở đầu" for g in groups)
	# phần mở đầu chỉ tồn tại nếu có tiêu đề sau nó
	if groups and not has_heading:
		groups = []

	if not groups:
		groups = _fallback(pages)
	if not groups:
		raise ExtractionError("Không tách được mục nào từ tệp")

	seen, out = {}, []
	for no, heading, rows in groups:
		seen[no] = seen.get(no, 0) + 1
		if seen[no] > 1:
			no = f"{no}-{seen[no]}"
		text = "\n".join(ln for _, ln in rows).strip()
		pgs = [p for p, ln in rows if p is not None and ln.strip()]
		first = rows[0][0]
		parts = _split_parts(rows) if strict and heading != "Phần mở đầu" else None
		out.append(Section(no, heading[:HEADING_MAX], first, pgs[-1] if pgs else first, text, parts))
	return out


def _fallback(pages):
	groups = []
	numbered = [p for p in pages if _page_no(p) is not None]
	if numbered:
		for p in numbered:
			if (p.text or "").strip():
				n = f"Trang {p.number}"
				groups.append([n, n, [(p.number, ln) for ln in p.text.splitlines()]])
		return groups
	text = "\n".join(p.text or "" for p in pages)
	first = next((ln.strip() for ln in text.splitlines() if ln.strip()), None)
	if first:
		groups.append(["1", first, [(None, ln) for ln in text.splitlines()]])
	return groups
