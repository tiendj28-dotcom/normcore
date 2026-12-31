"""Bộ mức phụ cấp (FEAT-040; FR-RES-027 đến 030; DI-18; AMD-ND192-01 mục 5.1)."""

from decimal import Decimal

import frappe
from frappe import _
from frappe.model.document import Document
from frappe.utils import cint, flt, getdate, today

from normcore.core import settings
from normcore.costing import allowance
from normcore.library.search import normalize_doc_number

DT = "NC Allowance Rate Set"
STATE_EDITORS = {"NC Admin", "System Manager"}


class StateSourceError(frappe.PermissionError):
	"""Người không phải quản trị ghi bộ mức nhà nước; màn hình hiện nguyên câu báo này (NORM-117 YC-39)."""

	shows_message = True


def can_edit_state() -> bool:
	return bool(STATE_EDITORS & set(frappe.get_roles()))


def money(v) -> str:
	return f"{int(flt(v)):,}".replace(",", ".") if flt(v) == int(flt(v)) else str(v)


def _day(d) -> str:
	return getdate(d).strftime("%d/%m/%Y")


def label_of(title, doc_no) -> str:
	"""Tên bộ mức kèm số văn bản; tên đã nêu số văn bản thì không ghi lại (YC-35)."""
	title, doc_no = (title or "").strip(), (doc_no or "").strip()
	return title if not doc_no or doc_no.casefold() in title.casefold() else f"{title} · {doc_no}"


def to_rate_set(doc) -> allowance.RateSet:
	return allowance.RateSet(
		doc.name or "",
		doc.source,
		getdate(doc.effective_from),
		getdate(doc.effective_to) if doc.effective_to else None,
		bool(cint(doc.apply_cap)),
		{(r.allowance_class, r.role): Decimal(str(r.amount or 0)) for r in doc.surgery_rates},
		{r.facility_class: Decimal(str(r.amount or 0)) for r in doc.oncall_rates},
		# tiền ăn phiên trực chỉ lấy ở bộ mức nhà nước (YC-12)
		Decimal(str(doc.meal_support)) if doc.source == allowance.STATE and flt(doc.meal_support) else None,
		label_of(doc.title, doc.doc_no),
	)


def load_sets(source=None) -> tuple:
	"""Mọi bộ mức trong CSDL, sắp theo ngày hiệu lực. Mã máy chủ gọi; quyền do nơi gọi kiểm."""
	filters = {"source": source} if source else {}
	names = frappe.get_all(DT, filters, pluck="name", order_by="effective_from, name")
	return tuple(to_rate_set(frappe.get_doc(DT, n)) for n in names)


def excess_text(row) -> str:
	(cls, role), own, state = row
	return _("{0}, {1}: mức của đơn vị {2}, mức nhà nước {3}").format(
		allowance.CLASS_LABEL[cls], allowance.ROLE_LABEL[role], money(own), money(state)
	)


def lowered_rates(group) -> list[dict]:
	"""FR-ADM-008: các mức của đơn vị (còn hoặc sẽ có hiệu lực) sẽ bị hạ về mức nhà nước khi thuộc `group`."""
	if group not in allowance.GROUPS:
		return []
	sets, now, out = load_sets(), getdate(today()), []
	for own in sets:
		if own.source != allowance.HOSPITAL or (own.end and own.end < now):
			continue
		state = allowance.state_set(sets, max(own.start, now))
		if state is None:
			continue
		out += [
			{"rate_set": own.name, "text": excess_text(r)}
			for r in allowance.surgery_excess(own, state, group)
		]
	return out


class NCAllowanceRateSet(Document):
	def validate(self):
		self._check_source()
		self._check_fields()
		self._check_overlap()
		if self.source == allowance.HOSPITAL:
			self._check_hospital_rates()
		else:
			self._check_state_complete()

	def _check_source(self):
		prev = None if self.is_new() else self.get_doc_before_save()
		installing = bool(self.flags.nc_install)
		if (prev and cint(prev.is_system)) and not installing:
			frappe.throw(_("Bộ mức nhà nước nạp sẵn chỉ đọc, không sửa được"))
		if not installing:
			self.is_system = 0
		if prev and prev.source != self.source:
			frappe.throw(_("Không đổi được nguồn của bộ mức đã lưu"))
		if self.source == allowance.STATE:
			if not installing and not can_edit_state():
				frappe.throw(_("Chỉ quản trị được tạo, sửa bộ mức nhà nước"), StateSourceError)
		else:
			self.apply_cap = 0
			self.meal_support = 0  # YC-12: tiền ăn luôn theo mức nhà nước

	def _check_fields(self):
		errors = []
		if self.effective_to and getdate(self.effective_to) < getdate(self.effective_from):
			errors.append(_("Hiệu lực đến phải từ ngày Hiệu lực từ trở đi"))
		if self.source == allowance.HOSPITAL and not self.attachment:
			errors.append(_("Đính kèm tệp quy chế chi tiêu nội bộ"))
		seen = set()
		for r in self.surgery_rates:
			key, label = (
				(r.allowance_class, r.role),
				f"{allowance.CLASS_LABEL.get(r.allowance_class, r.allowance_class)}, {allowance.ROLE_LABEL.get(r.role, r.role)}",
			)
			if key in seen:
				errors.append(_("{0}: khai hai lần").format(label))
			seen.add(key)
			if flt(r.amount) <= 0:
				errors.append(_("{0}: nhập mức lớn hơn 0, hoặc bỏ dòng để dùng mức nhà nước").format(label))
		for r in self.oncall_rates:
			label = _("Mức trực hạng {0}").format(r.facility_class)
			if r.facility_class in seen:
				errors.append(_("{0}: khai hai lần").format(label))
			seen.add(r.facility_class)
			if flt(r.amount) <= 0:
				errors.append(_("{0}: nhập mức lớn hơn 0, hoặc bỏ dòng để dùng mức nhà nước").format(label))
		if flt(self.meal_support) < 0:
			errors.append(_("Tiền ăn một phiên trực không được âm"))
		if errors:
			frappe.throw("<br>".join(errors), title=_("Bộ mức chưa hợp lệ"))

	def _check_overlap(self):
		"""DI-18."""
		hits = allowance.overlapping(load_sets(self.source), to_rate_set(self))
		if hits:
			listed = "; ".join(
				f"{s.label} ({_day(s.start)} - {_day(s.end) if s.end else _('nay')})" for s in hits
			)
			frappe.throw(_("Thời gian hiệu lực chồng lấn với bộ mức cùng nguồn: {0}").format(listed))

	def _check_state_complete(self):
		"""Bộ mức nhà nước là mức gốc của mọi dịch vụ: thiếu mức nào thì tính giá thiếu mức đó."""
		rate_set = to_rate_set(self)
		lacking = [
			f"{allowance.CLASS_LABEL[c]}, {allowance.ROLE_LABEL[r]}"
			for c in allowance.CLASSES
			for r in allowance.ROLES
			if (c, r) not in rate_set.surgery
		] + [_("Mức trực hạng {0}").format(f) for f in allowance.FACILITY_CLASSES if f not in rate_set.oncall]
		if lacking:
			frappe.throw(_("Bộ mức nhà nước còn thiếu: {0}").format("; ".join(lacking)))

	def _check_hospital_rates(self):
		"""FR-RES-029, FR-RES-030."""
		group = settings.get("autonomy_group")
		if not group:
			frappe.throw(
				_(
					"Chưa khai nhóm tự chủ tài chính. Khai ở Tham số vận hành, mục Phân loại đơn vị, rồi nhập mức của đơn vị"
				)
			)
		own = to_rate_set(self)
		state = allowance.state_set(load_sets(allowance.STATE), own.start)
		if state is None:
			frappe.throw(_("Không có bộ mức nhà nước có hiệu lực tại ngày {0}").format(_day(own.start)))
		errors = [excess_text(r) for r in allowance.surgery_excess(own, state, group)]
		if errors:
			errors.insert(0, _("{0} không được chi phẫu thuật, thủ thuật vượt mức nhà nước:").format(group))
		for cls, own_rate, base in allowance.oncall_errors(own, state, group):
			text = (
				_("Mức trực hạng {0} là {1}, thấp hơn mức nhà nước {2}")
				if allowance.self_decide(group)
				else _("Mức trực hạng {0} là {1}, phải đúng bằng mức nhà nước {2}")
			)
			errors.append(text.format(cls, money(own_rate), money(base)))
		if errors:
			frappe.throw("<br>".join(errors), title=_("Mức phụ cấp không hợp lệ"))

	def on_trash(self):
		if cint(self.is_system):
			frappe.throw(_("Bộ mức nhà nước nạp sẵn chỉ đọc, không xóa được"))


STATE_TITLES = {
	"QD73": ("Mức phụ cấp theo Quyết định 73/2011/QĐ-TTg", "2011-12-28"),
	"ND192": ("Mức phụ cấp theo Nghị định 192/2026/NĐ-CP", "2026-05-30"),
}


def link_legal_documents(document=None):
	"""YC-14: gắn văn bản thư viện cùng số hiệu vào bộ mức chưa liên kết. `document`: chỉ xét văn bản này."""
	sets = frappe.get_all(DT, {"legal_document": ["is", "not set"]}, ["name", "doc_no"])
	if not sets:
		return
	docs = frappe.get_all(
		"NC Legal Document",
		{"name": document} if document else {},
		["name", "doc_number"],
		order_by="creation",
	)
	by_number = {normalize_doc_number(d.doc_number): d.name for d in reversed(docs) if d.doc_number}
	for s in sets:
		found = by_number.get(normalize_doc_number(s.doc_no))
		if found:  # chỉ điền liên kết tra cứu, không đổi mức nên không qua `validate` của bộ chỉ đọc
			frappe.db.set_value(DT, s.name, "legal_document", found, update_modified=False)


def ensure_state_rate_sets():
	"""FR-RES-027: nạp hai bộ mức nhà nước; chạy lại không trùng, không ghi đè."""
	for s in allowance.STATE_SETS:
		if frappe.db.exists(DT, {"is_system": 1, "doc_no": s.label}):
			continue
		title, doc_date = STATE_TITLES[s.name]
		doc = frappe.get_doc(
			{
				"doctype": DT,
				"title": title,
				"source": allowance.STATE,
				"doc_no": s.label,
				"doc_date": doc_date,
				"effective_from": s.start,
				"effective_to": s.end,
				"apply_cap": int(s.cap),
				"is_system": 1,
				"meal_support": float(s.meal),
				"surgery_rates": [
					{"allowance_class": c, "role": r, "amount": float(s.surgery[(c, r)])}
					for c in allowance.CLASSES
					for r in allowance.ROLES
				],
				"oncall_rates": [{"facility_class": k, "amount": float(v)} for k, v in s.oncall.items()],
			}
		)
		doc.flags.nc_install = True
		doc.insert(ignore_permissions=True)
