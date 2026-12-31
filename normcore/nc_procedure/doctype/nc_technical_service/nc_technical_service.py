import frappe
from frappe import _
from frappe.model.document import Document

from normcore.costing import allowance
from normcore.procedure import service_rules, technique_catalog

CATALOG_FIELDS = ("technique_name", "chapter", "moh_stt", "legacy_codes", "pttt_class")


class NCTechnicalService(Document):
	def before_insert(self):
		# Đặt tên theo service_code chạy sau before_insert: mã danh mục phải có trước đó
		self.apply_catalog()

	def before_validate(self):
		self.apply_catalog()
		self.apply_allowance_class()

	def apply_allowance_class(self):
		"""FR-SVC-015: mặc định bằng phân loại phẫu thuật, thủ thuật; đổi khác mặc định phải có lý do."""
		before = None if self.is_new() else self.get_doc_before_save()
		default = self.pttt_class if self.pttt_class in allowance.CLASSES else None
		followed = before is not None and before.pttt_class == self.allowance_class != self.pttt_class
		if not self.allowance_class or followed:
			self.allowance_class = default
		if not default or self.allowance_class == default:
			self.allowance_class_reason = None
		elif not (self.allowance_class_reason or "").strip():
			frappe.throw(
				_("Nhập lý do chọn loại hưởng phụ cấp khác phân loại {0} của danh mục").format(
					self.pttt_class
				)
			)

	def apply_catalog(self):
		"""AMD-SVC2538-01, FR-SVC-013, FR-SVC-014: dịch vụ trong danh mục QĐ 2538 lấy mã, tên, chương,
		STT chung, mã TT 43/21, phân loại PTTT từ danh mục; dịch vụ ngoài danh mục tự đặt mã và tên (TBD-19)."""
		is_new = self.is_new()
		if is_new and not self.catalog_code and not self.out_of_catalog and self.service_code:
			# Nhập Excel, API, dữ liệu cũ: mã có trong danh mục thì coi là mã danh mục
			code = self.service_code.strip()
			if frappe.db.exists("NC Technique Catalog", code):
				self.catalog_code = code
		if self.catalog_code and not self.out_of_catalog:
			cat = frappe.db.get_value("NC Technique Catalog", self.catalog_code, CATALOG_FIELDS, as_dict=True)
			if not cat:
				frappe.throw(_("Mã {0} không có trong danh mục kỹ thuật QĐ 2538").format(self.catalog_code))
			if is_new:
				self.service_code = self.catalog_code
			elif self.service_code != self.catalog_code:
				frappe.throw(
					_("Dịch vụ {0} đã lưu với mã {0}, không gắn được với mã danh mục {1}").format(
						self.service_code, self.catalog_code
					)
				)
			self.service_name = cat.technique_name
			self.specialty = cat.chapter
			self.moh_stt = cat.moh_stt
			self.legacy_codes = cat.legacy_codes
			self.pttt_class = cat.pttt_class
			return
		self.out_of_catalog = 1
		self.catalog_code = None
		self.moh_stt = None
		self.legacy_codes = None
		self.pttt_class = None
		if is_new and technique_catalog.looks_like_catalog_code(self.service_code):
			frappe.throw(
				_(
					"Mã dạng số chương.STT dành cho danh mục QĐ 2538; mã {0} không có trong danh mục. "
					"Dịch vụ ngoài danh mục cần mã khác dạng này"
				).format(self.service_code)
			)

	def validate(self):
		self.validate_departments()
		self.validate_paraclinical()
		self.validate_external_codes()
		self.validate_price_history()

	def validate_departments(self):
		"""Một khoa chỉ xuất hiện một lần trong khoa thực hiện (FR-SVC-003, ASM-056)."""
		seen = set()
		for row in self.departments or []:
			if row.department in seen:
				frappe.throw(
					_("Khoa {0} bị gán hai lần cho dịch vụ {1}").format(row.department, self.service_code)
				)
			seen.add(row.department)

	def validate_paraclinical(self):
		"""FR-SVC-008, FR-SVC-010, FR-SVC-011: hàm thuần ở procedure/service_rules.py."""
		values = {
			f: self.get(f)
			for f in (
				"service_code",
				"is_paraclinical",
				"cls_group",
				"result_unit",
				"is_panel",
				"is_send_out",
				"send_out_price",
			)
		}
		values["panel_components"] = [c.as_dict() for c in self.panel_components or []]
		errors = service_rules.cls_errors(values)
		if errors:
			frappe.throw("<br>".join(_(e) for e in errors))
		if not self.is_paraclinical and not self.is_new() and self.get_doc_before_save():
			if self.get_doc_before_save().is_paraclinical:
				systems = frappe.get_all("NC Test System", {"technical_service": self.name}, pluck="name")
				if systems:
					frappe.throw(
						_(
							"Không bỏ được cờ cận lâm sàng của dịch vụ {0} khi còn hệ thống xét nghiệm: {1}"
						).format(self.service_code, ", ".join(systems))
					)

	def validate_external_codes(self):
		"""FR-SVC-009, DI-09: một cặp (hệ thống nguồn, mã ngoài) chỉ thuộc một dịch vụ."""
		rows = [r.as_dict() for r in self.external_codes or []]
		for r in self.external_codes or []:
			r.external_code = service_rules.normalize_code(r.external_code)
		dups = service_rules.duplicate_codes(rows)
		if dups:
			system, code = dups[0]
			frappe.throw(
				_("Mã {0} {1} bị khai hai lần trong dịch vụ {2}").format(system, code, self.service_code)
			)
		if not rows:
			return
		mine = {service_rules.code_key(r["source_system"], r["external_code"]) for r in rows}
		others = frappe.get_all(
			"NC Service Code Map",
			filters={"parenttype": "NC Technical Service", "parent": ["!=", self.name or ""]},
			fields=["parent", "source_system", "external_code"],
		)
		for o in others:
			if service_rules.code_key(o.source_system, o.external_code) in mine:
				name = frappe.db.get_value("NC Technical Service", o.parent, "service_name")
				frappe.throw(
					_("Mã {0} {1} đã gắn với dịch vụ {2} — {3}").format(
						o.source_system, o.external_code, o.parent, name
					)
				)

	def validate_price_history(self):
		"""DI-07, FR-PRICE-010: `approved_prices` chỉ thêm dòng qua api.price_proposal (flags.price_history_write)."""
		if self.flags.price_history_write:
			return
		before = self.get_doc_before_save()
		old = [self._history_key(r) for r in (before.approved_prices if before else [])]
		new = [self._history_key(r) for r in self.approved_prices or []]
		if old != new:
			frappe.throw(_("Lịch sử giá chỉ ghi qua phê duyệt phương án giá, không sửa tay"))

	@staticmethod
	def _history_key(row):
		return (
			row.name,
			row.price_category,
			str(row.price),
			str(row.effective_date),
			row.price_proposal,
			row.authority_doc_no,
		)
