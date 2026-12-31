import frappe
from frappe import _
from frappe.model.document import Document

from normcore.core import audit, settings
from normcore.costing import allowance

POSITIVE = (
	("min_time_study_cases", "Số ca bấm giờ tối thiểu"),
	("price_valid_months", "Hạn tham chiếu đơn giá (tháng)"),
	("benchmark_window_months", "Cửa sổ giá tham chiếu (tháng)"),
	("min_benchmark_facilities", "Số đơn vị tham chiếu tối thiểu"),
)
AUTONOMY_FIELDS = ("autonomy_group", "facility_class")
CLEARED_WITH_GROUP = ("autonomy_doc_no", "autonomy_doc_date", "facility_class")


class NCSettings(Document):
	def validate(self):
		from normcore.costing import compliance

		try:
			compliance.reminder_days(self.compliance_reminder_days)  # FR-ADM-006: không âm
		except ValueError:
			frappe.throw(_("Số ngày nhắc hạn hồ sơ tuân thủ không được âm"))
		for field, label in POSITIVE:
			value = self.get(field)
			if value in (None, ""):  # chưa đặt (site cũ): lưu mặc định, tránh lưu 0 làm hỏng lần lưu sau
				value = settings.DEFAULTS[field]
				self.set(field, value)
			if value is not None and int(value) <= 0:
				frappe.throw(_("{0} phải lớn hơn 0").format(_(label)))
		if self.approval_reminder_days is not None and int(self.approval_reminder_days) <= 0:
			frappe.throw(_("Số ngày nhắc duyệt phải lớn hơn 0"))
		# AMD-007-01: thư ký hội đồng phải có vai trò NC Council Member
		if self.council_secretary and "NC Council Member" not in frappe.get_roles(self.council_secretary):
			frappe.throw(_("Thư ký hội đồng phải là người dùng có vai trò NC Council Member"))
		self.validate_autonomy()

	def validate_autonomy(self):
		"""FR-ADM-007, FR-ADM-008: nhóm tự chủ, văn bản phân loại, hạng cơ sở; đổi giá trị đã khai phải có lý do mới."""
		before = self.get_doc_before_save()
		old = {f: (before.get(f) or None) if before else None for f in AUTONOMY_FIELDS}
		if not self.autonomy_group:
			if old["autonomy_group"]:  # YC-16: trả về chưa khai, kèm lý do; phần đi theo nhóm được xóa cùng
				self._need_change_reason(before)
				for f in CLEARED_WITH_GROUP:
					self.set(f, None)
			return
		if self.autonomy_group not in allowance.GROUPS:
			frappe.throw(_("Chọn một trong bốn nhóm tự chủ tài chính"))
		missing = [
			_(self.meta.get_label(f))
			for f in ("autonomy_doc_no", "autonomy_doc_date", "facility_class")
			if not str(self.get(f) or "").strip()
		]
		if missing:
			frappe.throw(_("Phân loại đơn vị còn thiếu: {0}").format(", ".join(missing)))
		changed = [f for f in AUTONOMY_FIELDS if old[f] and old[f] != self.get(f)]
		if changed:
			self._need_change_reason(before)
		if "autonomy_group" in changed:
			self.flags.nc_group_changed = True

	def _need_change_reason(self, before):
		reason = (self.autonomy_change_reason or "").strip()
		if not reason or reason == (before.autonomy_change_reason or "").strip():
			frappe.throw(_("Nhập lý do thay đổi nhóm tự chủ hoặc hạng cơ sở y tế"))

	def on_update(self):
		audit.log_config(self)
		if self.flags.nc_group_changed:
			self.warn_lowered_rates()
		# TC-CLS-28: đổi số ngày nhắc thì trạng thái hồ sơ tính lại ngay (ASM-101)
		before = self.get_doc_before_save()
		if before is not None and before.compliance_reminder_days == self.compliance_reminder_days:
			return
		from normcore.api.compliance import refresh_all_statuses

		refresh_all_statuses()

	def warn_lowered_rates(self):
		"""FR-ADM-008, TC-ALW-09: chuyển sang Nhóm 3, 4 khi đang có mức vượt thì vẫn lưu và liệt kê mức sẽ bị hạ."""
		from normcore.nc_costing.doctype.nc_allowance_rate_set.nc_allowance_rate_set import lowered_rates

		rows = lowered_rates(self.autonomy_group)
		if rows:
			frappe.msgprint(
				_("Khi tính giá, các mức sau của đơn vị được hạ về mức nhà nước:")
				+ "<br>"
				+ "<br>".join(r["text"] for r in rows),
				title=_("Mức phụ cấp vượt quy định"),
				indicator="orange",
			)
