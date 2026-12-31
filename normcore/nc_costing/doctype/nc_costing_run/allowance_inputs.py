"""Mục "Phụ cấp" của lần tính giá (FEAT-040; FR-COST-033, 034, 036, 039; DI-20; AMD-ND192-01).

Nhóm tự chủ, hạng cơ sở và bộ mức lấy từ cấu hình lúc lập và lúc chạy lần tính; lần tính đã khóa giữ số đã ghi.
"""

from decimal import Decimal

import frappe
from frappe import _
from frappe.utils import cint, flt, getdate

from normcore.core import settings
from normcore.costing import accounting, allowance
from normcore.nc_costing.doctype.nc_allowance_rate_set.nc_allowance_rate_set import load_sets

# Trường người dùng nhập; đổi là đổi đầu vào của lần tính
INPUTS = (
	"surgery_state_pct",
	"surgery_state_pct_reason",
	"oncall_factor",
	"oncall_factor_reason",
	"surgery_split_confirmed",
	"surgery_split_reason",
)
# Trường hệ thống ghi
DERIVED = (
	"autonomy_group",
	"facility_class",
	"state_rate_set",
	"hospital_rate_set",
	"surgery_state_pct_suggested",
	"oncall_factor_suggested",
)
PCT, FACTOR = "surgery_state_pct", "oncall_factor"
DIGITS = {PCT: 2, FACTOR: 6}


def _import_lines(name) -> list:
	if not name:
		return []
	return frappe.get_all(
		"NC Accounting Import Line",
		{
			"parent": name,
			"parenttype": "NC Accounting Import",
			"cost_category": ["in", [allowance.LABOR_SURGERY, allowance.LABOR_ONCALL]],
		},
		["cost_category", "amount", "is_excluded", "funding_source"],
	)


def suggest(run) -> dict:
	"""Giá trị của các trường `DERIVED` theo cấu hình hiện tại; chưa khai nhóm thì mọi trường trống."""
	group, facility = settings.get("autonomy_group"), settings.get("facility_class")
	out = {**dict.fromkeys(DERIVED), "surgery_state_pct_suggested": 0}
	if not group:
		return out
	out.update(autonomy_group=group, facility_class=facility)
	if not (run.costing_date and run.fiscal_year):
		return out
	sets, on = load_sets(), getdate(run.costing_date)
	state, own = allowance.state_set(sets, on), allowance.hospital_set(sets, on)
	pct = Decimal(0)
	if not allowance.self_decide(group):
		pct = allowance.suggested_state_pct(*accounting.surgery_amounts(_import_lines(run.accounting_import)))
	factor = allowance.oncall_factor(cint(run.fiscal_year), on, group, facility, sets) if facility else None
	out.update(
		state_rate_set=state.name if state else None,
		hospital_rate_set=own.name if own else None,
		surgery_state_pct_suggested=float(pct),
		oncall_factor_suggested=float(factor) if factor is not None else None,
	)
	return out


def _same(field, a, b) -> bool:
	return round(flt(a), DIGITS[field]) == round(flt(b), DIGITS[field])


def _resolve(run, prev, field, suggested, label):
	"""Ô để trống, hoặc đang theo số đề xuất cũ mà người dùng không sửa, thì theo số đề xuất mới; khác thì phải có lý do.
	Số 0 là số người dùng nhập, không phải ô trống: tỷ lệ 0% được nhận kèm lý do, hệ số 0 bị từ chối (YC-38)."""
	value, reason_field = run.get(field), f"{field}_reason"
	untouched = prev is not None and _same(field, value, prev.get(field))
	followed = prev is not None and _same(field, prev.get(field), prev.get(f"{field}_suggested"))
	if value is None or (untouched and followed):
		run.set(field, suggested)
		run.set(reason_field, None)
	elif field == FACTOR and flt(value) <= 0:
		frappe.throw(_("{0} phải lớn hơn 0").format(label))
	elif _same(field, value, suggested):
		run.set(reason_field, None)
	elif not (run.get(reason_field) or "").strip():
		frappe.throw(_("{0} khác số đề xuất: nhập lý do").format(label))


def apply(run, prev) -> None:
	"""Đặt trường `DERIVED` và số mặc định của `INPUTS`. `prev`: bản trước khi sửa, None khi tạo mới."""
	found = suggest(run)
	group = found["autonomy_group"]
	pct_label, factor_label = _("Tỷ lệ do ngân sách nhà nước bảo đảm"), _("Hệ số quy đổi quỹ trực")
	if run.get(PCT) is not None and not 0 <= flt(run.get(PCT)) <= 100:
		frappe.throw(_("{0} phải từ 0% đến 100%").format(pct_label))
	if run.get(FACTOR) is not None and flt(run.get(FACTOR)) < 0:
		frappe.throw(_("{0} phải lớn hơn 0").format(factor_label))
	if not group or allowance.self_decide(group):  # DI-20
		edited = flt(run.get(PCT)) and (prev is None or not _same(PCT, run.get(PCT), prev.get(PCT)))
		if group and edited:
			frappe.throw(_("{0}: tỷ lệ do ngân sách nhà nước bảo đảm cố định bằng 0%").format(group))
		run.set(PCT, 0)
		run.set(f"{PCT}_reason", None)
	else:
		_resolve(run, prev, PCT, found["surgery_state_pct_suggested"], pct_label)
	if found["oncall_factor_suggested"] is None:
		run.set(FACTOR, None)
		run.set(f"{FACTOR}_reason", None)
	else:
		_resolve(run, prev, FACTOR, found["oncall_factor_suggested"], factor_label)
	for f in DERIVED:
		run.set(f, found[f])
	if not cint(run.get("surgery_split_confirmed")):
		run.surgery_split_reason = None
	elif not (run.surgery_split_reason or "").strip():
		frappe.throw(_("Nhập lý do chạy khi số kế toán chưa tách phụ cấp phẫu thuật, thủ thuật"))


def _norm_sets(eligible) -> list:
	names = {e["norm_set"] for e in eligible if e.get("norm_set")}
	return sorted(
		names | {t["norm_set"] for e in eligible for t in e.get("test_systems") or [] if t["norm_set"]}
	)


def per_case_in_scope(eligible) -> bool:
	return bool(
		frappe.db.exists(
			"NC Norm Line",
			{
				"parenttype": "NC Norm Set",
				"parent": ["in", _norm_sets(eligible) or [""]],
				"labor_basis": allowance.PER_CASE,
				"is_excluded": 0,
			},
		)
	)


def prepare_run(run, eligible) -> None:
	"""Kiểm trước khi chạy rồi ghi nhóm, bộ mức, số đề xuất theo cấu hình lúc chạy vào lần tính."""
	per_case = per_case_in_scope(eligible)
	amounts = [r for r in _import_lines(run.accounting_import) if not cint(r.is_excluded) and flt(r.amount)]
	surgery = [r for r in amounts if r.cost_category == allowance.LABOR_SURGERY]
	if per_case or amounts:  # FR-COST-033
		missing = [
			label
			for field, label in (
				("autonomy_group", _("Nhóm tự chủ tài chính")),
				("facility_class", _("Hạng cơ sở y tế")),
			)
			if not settings.get(field)
		]
		if missing:
			frappe.throw(
				_("Chưa chạy được: khai {0} ở Tham số vận hành, mục Phân loại đơn vị").format(
					", ".join(missing)
				)
			)
	if per_case and not surgery and not cint(run.surgery_split_confirmed):  # FR-COST-039
		frappe.throw(
			_("{0}. Xác nhận và ghi lý do ở mục Phụ cấp của lần tính rồi chạy lại").format(
				_(allowance.UNSPLIT_WARNING)
			)
		)
	apply(run, frappe._dict(run.as_dict()))
	if per_case or amounts:
		if not run.state_rate_set:
			frappe.throw(_("Không có bộ mức phụ cấp nhà nước có hiệu lực tại ngày tính giá"))
		if not run.oncall_factor_suggested:
			frappe.throw(_("Bộ mức phụ cấp nhà nước không phủ hết năm {0}").format(run.fiscal_year))
	numeric = {
		PCT,
		FACTOR,
		f"{PCT}_suggested",
		f"{FACTOR}_suggested",
		"surgery_split_confirmed",
	}  # cột số không nhận NULL
	# không dùng `run.db_set`: hàm đó gọi `on_change`, ghi trùng sự kiện chuyển trạng thái (FR-AUD-001)
	frappe.db.set_value(
		run.doctype,
		run.name,
		{f: (run.get(f) or 0) if f in numeric else run.get(f) for f in (*DERIVED, *INPUTS)},
		update_modified=False,
	)


def warnings(run, ctx, eligible) -> list[str]:
	"""Cảnh báo cấp lần tính: số kế toán chưa tách (FR-COST-039), mức của đơn vị bị hạ (FR-ADM-008)."""
	if not per_case_in_scope(eligible):
		return []
	out = []
	if cint(run.get("surgery_split_confirmed")) and not any(
		not cint(r.is_excluded) and r.cost_category == allowance.LABOR_SURGERY
		for r in _import_lines(run.accounting_import)
	):
		out.append(f"{allowance.UNSPLIT_WARNING}: {run.surgery_split_reason}")
	capped = set()
	for ns in ctx.norm_sets.values():
		cls = ctx.allowance.classes.get(ns.technical_service)
		for ln in ns.lines:
			if ln.labor_basis != allowance.PER_CASE or ln.is_excluded or not allowance.has_class(cls):
				continue
			found = ctx.allowance.applied(cls, ln.allowance_role)
			if found and found.capped:
				capped.add((cls, ln.allowance_role))
	for cls in allowance.CLASSES:
		for role in allowance.ROLES:
			if (cls, role) in capped:
				label = f"{allowance.CLASS_LABEL[cls]}, {allowance.ROLE_LABEL[role]}"
				out.append(f"{allowance.CAPPED_WARNING}: {label}")
	return out


class AllowanceContext:
	"""Bộ mức, nhóm, tỷ lệ của một lần tính; lấy theo số đã ghi trên lần tính, không theo cấu hình đang sửa."""

	def __init__(self, run, services):
		self.group, self.facility = run.get("autonomy_group"), run.get("facility_class")
		self.on, self.year = getdate(run.costing_date), cint(run.fiscal_year)
		self.state_pct = (
			Decimal(0)
			if not self.group or allowance.self_decide(self.group)
			else Decimal(str(round(flt(run.get(PCT)), 2))) / 100
		)
		factor = round(flt(run.get(FACTOR)), 6)
		self.oncall_factor = Decimal(str(factor)) if factor else Decimal(1)
		self.sets = load_sets() if self.group else ()
		self.classes = {
			r.name: r.allowance_class
			for r in frappe.get_all(
				"NC Technical Service",
				{"name": ["in", sorted(services) or [""]]},
				["name", "allowance_class"],
			)
		}
		self._applied, self._average = {}, {}

	def applied(self, cls, role):
		key = (cls, role)
		if key not in self._applied:
			self._applied[key] = allowance.applied(self.on, self.group, cls, role, self.sets)
			self._average[key] = allowance.average_rate(self.year, self.group, cls, role, self.sets)
		return self._applied[key]

	def average(self, cls, role):
		self.applied(cls, role)
		return self._average[(cls, role)]

	def as_meta(self) -> dict:
		return {
			"autonomy_group": self.group,
			"facility_class": self.facility,
			"surgery_state_pct": str(self.state_pct * 100),
			"oncall_factor": str(self.oncall_factor),
			"service_classes": {k: v for k, v in sorted(self.classes.items()) if v},
			"rate_sets": [
				{
					"name": s.name,
					"label": s.label,
					"source": s.source,
					"effective_from": s.start,
					"effective_to": s.end,
				}
				for s in self.sets
			],
		}
