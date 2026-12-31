"""Phụ cấp phẫu thuật, thủ thuật và phụ cấp trực (FEAT-040; AMD-ND192-01; BR-COST-017 đến 021).

Module thuần Python, dùng Decimal, HALF_UP. Tên hàm và kết quả khớp `docs/golden/golden_allowance.py`.
Khác golden ở một điểm: golden giữ hai bộ mức nhà nước trong biến toàn cục, ở đây bộ mức là tham số (`sets`),
vì chúng nằm trong CSDL (NC Allowance Rate Set).
"""

from __future__ import annotations

from collections.abc import Iterable, Mapping
from dataclasses import dataclass, field
from datetime import date, timedelta
from decimal import ROUND_HALF_UP, Decimal
from itertools import pairwise

GROUPS = ("Nhóm 1", "Nhóm 2", "Nhóm 3", "Nhóm 4")
SELF_DECIDE = GROUPS[:2]  # đơn vị tự quyết mức chi phẫu thuật, thủ thuật
FACILITY_CLASSES = ("Đặc biệt hoặc I", "II", "Còn lại")
CLASSES = ("PD", "P1", "P2", "P3", "TD", "T1", "T2", "T3")
NONE = "NONE"  # "Không hưởng"
CLASS_LABEL = {
	"PD": "Phẫu thuật loại đặc biệt",
	"P1": "Phẫu thuật loại I",
	"P2": "Phẫu thuật loại II",
	"P3": "Phẫu thuật loại III",
	"TD": "Thủ thuật loại đặc biệt",
	"T1": "Thủ thuật loại I",
	"T2": "Thủ thuật loại II",
	"T3": "Thủ thuật loại III",
	NONE: "Không hưởng",
}
CHINH, PHU, GIUP_VIEC = "CHINH", "PHU", "GIUP_VIEC"
ROLES = (CHINH, PHU, GIUP_VIEC)
ROLE_LABEL = {CHINH: "Chính", PHU: "Phụ", GIUP_VIEC: "Giúp việc"}
TIME, PER_CASE = "TIME", "PER_CASE"  # cách tính của dòng nhân lực (FR-NORM-026)
LABOR_SURGERY, LABOR_ONCALL = "LABOR_SURGERY", "LABOR_ONCALL"
STATE, HOSPITAL = "Quy định nhà nước", "Quy chế chi tiêu nội bộ"
LINE_LABEL = "Phụ cấp phẫu thuật, thủ thuật"
MISSING_WARNING = "Chưa tính phụ cấp phẫu thuật, thủ thuật"  # FR-COST-041
UNSPLIT_WARNING = "Số kế toán chưa tách phụ cấp phẫu thuật, thủ thuật"  # FR-COST-039
CAPPED_WARNING = "Mức của đơn vị cao hơn mức nhà nước, đã dùng mức nhà nước"  # FR-ADM-008
STATE_LAW = "Nghị định 192/2026/NĐ-CP"
GROUP_NOTE = {
	True: "Nhóm 1, 2: đơn vị tự quyết mức chi phẫu thuật, thủ thuật theo quy chế chi tiêu nội bộ",
	False: f"Nhóm 3, 4: mức chi phẫu thuật, thủ thuật không vượt {STATE_LAW}",
}

_ZERO = Decimal(0)
_PROC_FACTOR = Decimal("0.3")  # khoản 2 Điều 4: thủ thuật = 0,3 lần phẫu thuật cùng loại


def _r(x: Decimal, places: str) -> Decimal:
	return x.quantize(Decimal(places), rounding=ROUND_HALF_UP)


def self_decide(group) -> bool:
	if group not in GROUPS:
		raise ValueError(f"Nhóm tự chủ không hợp lệ: {group}")
	return group in SELF_DECIDE


def has_class(allowance_class) -> bool:
	"""Dịch vụ có hưởng phụ cấp phẫu thuật, thủ thuật."""
	return allowance_class in CLASSES


@dataclass(frozen=True)
class RateSet:
	"""Một NC Allowance Rate Set. Mức để trống thì không có khóa trong `surgery`, `oncall`."""

	name: str
	source: str
	start: date
	end: date | None = None
	cap: bool = False
	surgery: Mapping = field(default_factory=dict)  # (loại, vai trò) -> mức
	oncall: Mapping = field(default_factory=dict)  # hạng cơ sở -> mức trực 24/24 giờ ngày thường
	meal: Decimal | None = None
	label: str = ""


def _at(sets: Iterable[RateSet], source: str, d: date) -> RateSet | None:
	hits = [s for s in sets if s.source == source and s.start <= d and (s.end is None or d <= s.end)]
	if len(hits) > 1:
		raise ValueError("DI-18: bộ mức phụ cấp cùng nguồn chồng lấn hiệu lực")
	return hits[0] if hits else None


def state_set(sets, d: date) -> RateSet | None:
	return _at(sets, STATE, d)


def hospital_set(sets, d: date) -> RateSet | None:
	return _at(sets, HOSPITAL, d)


def overlapping(sets: Iterable[RateSet], new: RateSet) -> list[RateSet]:
	"""DI-18: các bộ cùng nguồn (khác tên) có ngày hiệu lực chung với `new`."""
	return [
		s
		for s in sets
		if s.source == new.source
		and s.name != new.name
		and s.start <= (new.end or date.max)
		and new.start <= (s.end or date.max)
	]


# --- Kiểm khi lưu bộ mức của đơn vị (FR-RES-029, FR-RES-030) ---------------------------------------


def surgery_excess(own: RateSet, state: RateSet, group) -> list[tuple]:
	"""FR-RES-029: [((loại, vai trò), mức đơn vị, mức nhà nước)] vượt mức của Nhóm 3, 4."""
	if not state.cap or self_decide(group):
		return []
	return [
		(k, v, state.surgery[k])
		for k, v in sorted(own.surgery.items())
		if k in state.surgery and v > state.surgery[k]
	]


def oncall_errors(own: RateSet, state: RateSet, group) -> list[tuple]:
	"""FR-RES-030: [(hạng, mức đơn vị, mức nhà nước)]. Nhóm 1, 2 không thấp hơn; Nhóm 3, 4 đúng bằng."""
	if not state.cap:
		return []
	free = self_decide(group)
	return [
		(k, v, state.oncall[k])
		for k, v in own.oncall.items()
		if k in state.oncall and ((v < state.oncall[k]) if free else (v != state.oncall[k]))
	]


def rate_set_errors(own: RateSet, group, sets) -> list[tuple]:
	"""So với bộ mức nhà nước có hiệu lực tại ngày bắt đầu của bộ mức đơn vị (golden `rate_set_errors`)."""
	state = state_set(sets, own.start)
	if state is None:
		return []
	return surgery_excess(own, state, group) + [
		("ONCALL", v, base) for _k, v, base in oncall_errors(own, state, group)
	]


# --- BR-COST-017: mức áp dụng một người một ca -----------------------------------------------------


@dataclass(frozen=True)
class Applied:
	rate: Decimal
	state_rate: Decimal
	rate_set: RateSet  # bộ mức cho ra `rate`
	capped: bool = False  # mức của đơn vị bị hạ về mức nhà nước


def applied(d: date, group, cls: str, role: str, sets) -> Applied | None:
	"""None khi không có bộ mức nhà nước tại ngày `d` hoặc bộ đó thiếu mức."""
	st = state_set(sets, d)
	if st is None or (cls, role) not in st.surgery:
		return None
	state = st.surgery[(cls, role)]
	hs = hospital_set(sets, d)
	own = hs.surgery.get((cls, role)) if hs else None
	if own is None:
		return Applied(state, state, st)
	if self_decide(group) or not st.cap or own <= state:
		return Applied(own, state, hs)
	return Applied(state, state, st, True)


def applied_rate(d: date, group, cls: str, role: str, sets) -> Decimal | None:
	res = applied(d, group, cls, role, sets)
	return res.rate if res else None


def _periods(year: int, sets) -> list[tuple[date, int]]:
	"""Chia năm thành các đoạn không đổi bộ mức: [(ngày đầu đoạn, số ngày)]. Cùng kết quả với cộng từng ngày."""
	first, after = date(year, 1, 1), date(year + 1, 1, 1)
	cuts = {first}
	for s in sets:
		for d in (s.start, s.end + timedelta(days=1) if s.end else None):
			if d and first < d < after:
				cuts.add(d)
	marks = [*sorted(cuts), after]
	return [(a, (b - a).days) for a, b in pairwise(marks)]


def _year_average(year: int, sets, value) -> Decimal | None:
	total, days = _ZERO, 0
	for d, n in _periods(year, sets):
		v = value(d)
		if v is None:
			return None
		total += v * n
		days += n
	return total / days


def average_rate(year: int, group, cls: str, role: str, sets) -> Decimal | None:
	"""Mức bình quân theo ngày của năm tài chính, 4 số lẻ; chỉ dùng để đối soát (BR-COST-021)."""
	v = _year_average(year, sets, lambda d: applied_rate(d, group, cls, role, sets))
	return None if v is None else _r(v, "0.0001")


# --- BR-COST-018: một dòng phụ cấp theo ca ---------------------------------------------------------


def allowance_line(people, max_people, rate, state_pct) -> tuple[Decimal, Decimal, Decimal, Decimal]:
	"""(số người áp dụng, thành tiền trước khi trừ, tính vào giá, phần ngân sách nhà nước). `state_pct`: phân số."""
	people, rate, pct = Decimal(people), Decimal(rate), Decimal(state_pct)
	if people < 0 or rate < 0 or (max_people is not None and Decimal(max_people) < 0):
		raise ValueError("Số người và mức phụ cấp không được âm")
	if not 0 <= pct <= 1:
		raise ValueError("Tỷ lệ do ngân sách nhà nước bảo đảm phải từ 0% đến 100%")
	q = people if max_people is None else min(people, Decimal(max_people))  # BR-COST-007
	gross = _r(q * rate, "0.01")
	net = _r(q * rate * (1 - pct), "0.01")
	return q, gross, net, gross - net


# --- BR-COST-019: hệ số quy đổi quỹ trực -----------------------------------------------------------


def oncall_unit(d: date, group, facility: str, sets) -> Decimal | None:
	"""Giá trị một phiên trực 24/24 giờ ngày thường: mức trực + tiền ăn."""
	st = state_set(sets, d)
	if st is None or facility not in st.oncall:
		return None
	base, meal = st.oncall[facility], st.meal or _ZERO
	hs = hospital_set(sets, d)
	if hs is not None:
		own = hs.oncall.get(facility)
		if own is not None and self_decide(group):
			base = max(own, base) if st.cap else own
		if hs.meal is not None:
			meal = hs.meal
	return base + meal


def oncall_factor(year: int, on: date, group, facility: str, sets) -> Decimal | None:
	now = oncall_unit(on, group, facility, sets)
	avg = _year_average(year, sets, lambda d: oncall_unit(d, group, facility, sets))
	return None if now is None or not avg else _r(now / avg, "0.000001")


# --- FR-COST-034 -----------------------------------------------------------------------------------


def suggested_state_pct(state_amount, total) -> Decimal:
	"""Tỷ lệ (Percent, 40 = 40%) do ngân sách nhà nước bảo đảm theo số kế toán `LABOR_SURGERY`."""
	total = Decimal(total)
	return _ZERO if total <= 0 else _r(Decimal(state_amount) / total * 100, "0.01")


def missing_roles(lines: Iterable[Mapping]) -> list[str]:
	"""FR-NORM-028: vai trò chưa có dòng Phụ cấp theo ca (dòng đã loại trừ được tính là đã khai)."""
	have = {r.get("allowance_role") for r in lines if r.get("labor_basis") == PER_CASE}
	return [r for r in ROLES if r not in have]


def scale_surgery(surgery: Mapping) -> dict:
	"""Từ 4 dòng phẫu thuật {"D": (chính, phụ, giúp việc)...} sinh đủ 8 loại nhân 3 vai trò (khoản 2 Điều 4)."""
	out = {}
	for level, amounts in surgery.items():
		for role, a in zip(ROLES, amounts, strict=True):
			out[("P" + level, role)] = Decimal(a)
			out[("T" + level, role)] = Decimal(a) * _PROC_FACTOR
	return out


# Bộ mức nhà nước nạp sẵn (FR-RES-027; = golden `STATE_SETS`): QĐ 73/2011/QĐ-TTg và Điều 3, Điều 4 NĐ 192/2026/NĐ-CP
STATE_SETS = (
	RateSet(
		"QD73",
		STATE,
		date(2025, 1, 1),
		date(2026, 7, 14),
		False,
		scale_surgery(
			{
				"D": (280000, 200000, 120000),
				"1": (125000, 90000, 70000),
				"2": (65000, 50000, 30000),
				"3": (50000, 30000, 15000),
			}
		),
		dict(zip(FACILITY_CLASSES, (Decimal(115000), Decimal(90000), Decimal(65000)), strict=True)),
		Decimal(15000),
		"73/2011/QĐ-TTg",
	),
	RateSet(
		"ND192",
		STATE,
		date(2026, 7, 15),
		None,
		True,
		scale_surgery(
			{
				"D": (560000, 400000, 240000),
				"1": (250000, 180000, 140000),
				"2": (130000, 100000, 60000),
				"3": (100000, 60000, 40000),
			}
		),
		dict(zip(FACILITY_CLASSES, (Decimal(325000), Decimal(255000), Decimal(185000)), strict=True)),
		Decimal(40000),
		"192/2026/NĐ-CP",
	),
)
