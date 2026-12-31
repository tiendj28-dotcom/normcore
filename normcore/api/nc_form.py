"""Form nhập liệu chung của /nc cho danh mục và cấu hình (NORM-115 T14, T61; AMD-NORM115-04, -05).

Chỉ mở các DocType trong `FORMS`. Quyền, phạm vi khoa và ràng buộc vẫn do `doc.save()` kiểm (không
`ignore_permissions`); trường chỉ đọc, trường hệ thống và trường ngoài danh sách bị bỏ qua khi ghi.
"""

import frappe
from frappe import _
from frappe.utils import cint, flt

from normcore.api.allowance import is_system
from normcore.core import permissions as scope
from normcore.core.plain import strip_codes
from normcore.costing import allowance
from normcore.nc_costing.doctype.nc_allowance_rate_set.nc_allowance_rate_set import can_edit_state
from normcore.nc_costing.doctype.nc_costing_parameter_set.nc_costing_parameter_set import is_in_use
from normcore.nc_costing.doctype.nc_costing_run.nc_costing_run import EDITABLE_INPUTS

# skip: trường không đưa lên form; create: cho tạo mới; once: chỉ đặt lúc tạo; depends: điều kiện hiện thêm
# filters: {trường liên kết: điều kiện của ô chọn}; frozen: hàm (tên) -> True khi bản ghi đã khóa sửa
# T62, cùng cách ô nhập phản ứng trên Desk (bảng con ghi "bảng.trường"):
#   link_by: {trường liên kết: {trường của DocType đích: trường trên form}} lọc ô chọn theo ô khác
#   filters_when: {trường: [(điều kiện, bộ lọc)]}; hide_options: {trường: (điều kiện, giá trị bỏ khỏi ô chọn)}
#   hide_unless: {trường: (hàm trả True khi người gọi được dùng, giá trị bỏ khỏi ô chọn khi không)}
#   fetch: {trường liên kết: {trường trên form: (trường của DocType đích, ghi đè)}} tự điền sau khi chọn
#   lock: {trường: điều kiện} khóa ô của bản ghi đã lưu (trường có trong lock_new: khóa cả lúc thêm mới); hints: {trường: câu chỉ dẫn dưới ô}
FORMS = {
	"NC Test System": {},
	"NC QC Plan": {},
	"NC EQA Program": {"filters": {"services.technical_service": {"is_paraclinical": 1}}},
	"NC Item": {},
	"NC Item Price": {},
	"NC Equipment": {},
	"NC Room": {},
	"NC Equipment Compliance": {},
	"NC Legal Document": {},
	"NC Technical Service": {
		"once": ("catalog_code", "out_of_catalog"),
		# dịch vụ trong danh mục QĐ 2538 lấy tên, chuyên khoa từ danh mục (FR-SVC-013)
		"lock": {"specialty": "eval:!doc.out_of_catalog", "service_name": "eval:!doc.out_of_catalog"},
		"lock_new": ("service_name",),
		"link_by": {"catalog_code": {"chapter": "specialty"}},
		"fetch": {
			"catalog_code": {
				"specialty": ("chapter", True),
				"service_name": ("technique_name", True),
				"moh_stt": ("moh_stt", True),
				"legacy_codes": ("legacy_codes", True),
				"pttt_class": ("pttt_class", True),
			}
		},
	},
	"NC Norm Template": {},
	"NC Department": {},
	"NC Settings": {"create": False},
	# T61: các loại dữ liệu trước đây chỉ sửa được trên Desk
	"NC AI Settings": {"create": False},
	"NC AI Log": {"create": False},
	"NC Specialty": {},
	"NC Equipment Type": {},
	"NC Job Title": {},
	"NC Price Category": {},
	"NC Cost Center": {},
	# is_locked: ô cũ không ai bật; câu "đã dùng" của form lấy từ is_in_use (YC-24)
	"NC Costing Parameter Set": {"frozen": is_in_use, "skip": ("is_locked",)},
	"NC Allowance Rate Set": {
		"frozen": is_system,
		"hide_unless": {"source": (can_edit_state, [allowance.STATE])},
	},
	"NC Service Volume": {},
	"NC Test System Volume": {
		"hints": dict.fromkeys(
			("iqc_tests", "calibration_tests", "rerun_tests", "eqa_tests"),
			"Để trống thì khi tính giá số này được ước tính từ kế hoạch chất lượng.",
		)
	},
	"NC Stock Issue Actual": {},
	"NC Equipment Usage": {"hints": {"equipment": "Chỉ dùng cho thiết bị chia chi phí theo phút chiếm máy."}},
	"NC Allocation Rule": {
		"filters_when": {
			"cost_center": [
				("eval:doc.level === 'Cấp 2'", {"center_type": "Lâm sàng"}),
				("eval:doc.level !== 'Cấp 2'", {"center_type": "Hỗ trợ"}),
			]
		},
		"hide_options": {"driver": ("eval:doc.level === 'Cấp 2'", ["REVENUE", "HEADCOUNT", "AREA"])},
	},
	"NC Cost Center Driver": {},
	"NC Account Mapping": {},
	"NC Costing Run": {
		"filters": {"accounting_import": {"status": "Đã chốt"}},
		"skip": ("progress", "run_warnings", "allocation_warnings", "snapshot_file", "snapshot_hash"),
		"lock": dict.fromkeys(
			("surgery_state_pct", "surgery_state_pct_reason"),
			"eval:['Nhóm 1', 'Nhóm 2'].includes(doc.autonomy_group)",  # FR-COST-034: cố định 0%
		),
		"frozen": lambda name: frappe.db.get_value("NC Costing Run", name, "status") not in EDITABLE_INPUTS,
	},
	"NC Benchmark Facility": {},
	"NC Benchmark Price": {
		"fetch": {"technical_service": {"service_name_raw": ("service_name", False)}},
	},
	"NC CPI Index": {},
	"NC Procedure Change Request": {"create": False},
	"NC Technique Catalog": {"create": False},  # chỉ tra cứu: không vai trò nào có quyền ghi
	"NC Legal Section": {"create": False, "skip": ("service_mappings",)},
}
LAYOUT = {"Section Break", "Column Break", "Tab Break", "HTML", "Button", "Heading", "Fold"}
MONEY = {"unit_price"}  # tiền nhưng khai kiểu Float
TABLES = ("Table", "Table MultiSelect")
LINKED_DOCTYPES = {"NC Document Resource Link.linked_doctype": ("NC Item", "NC Equipment")}
SEARCH_LIMIT = 20


def _config(doctype):
	if doctype not in FORMS:
		frappe.throw(_("Loại dữ liệu này không sửa được ở đây"), frappe.PermissionError)
	return FORMS[doctype]


def _title_field(doctype):
	return "full_name" if doctype == "User" else frappe.get_meta(doctype).title_field


def _editable(df, config):
	if df.fieldtype in LAYOUT or df.hidden or df.read_only:
		return False
	return df.fieldname not in config.get("skip", ())


def _is_code(df):
	"""Trường làm tên bản ghi (autoname "field:..."): đặt một lần lúc tạo, như trên Desk."""
	return frappe.get_meta(df.parent).autoname == f"field:{df.fieldname}"


def _link_filters(df):
	"""Điều kiện của ô liên kết khai ngay trong DocType ("Link Filters") → {trường: giá trị hoặc [phép so, giá trị]}."""
	rows = frappe.parse_json(df.link_filters) if df.get("link_filters") else []
	return {r[1]: r[3] if r[2] == "=" else [r[2], r[3]] for r in rows}


def _field(df, config, section_depends=None, table=None):
	key = f"{table}.{df.fieldname}" if table else df.fieldname
	out = {
		"fieldname": df.fieldname,
		"label": strip_codes(_(df.label or df.fieldname)),
		"fieldtype": df.fieldtype,
		"options": df.options,
		"reqd": cint(df.reqd),
		"editable": _editable(df, config),
		"set_only_once": cint(df.set_only_once or _is_code(df) or df.fieldname in config.get("once", ())),
		"description": _(df.description or config.get("hints", {}).get(key) or ""),
		"default": df.default,
		"depends_on": [
			x for x in (section_depends, df.depends_on, config.get("depends", {}).get(df.fieldname)) if x
		],
		"mandatory_depends_on": df.mandatory_depends_on or "",
		"money": df.fieldtype == "Currency" or df.fieldname in MONEY,
	}
	choices = LINKED_DOCTYPES.get(f"{df.parent}.{df.fieldname}")
	if choices:
		out.update(fieldtype="Select", options="\n" + "\n".join(choices))
	elif df.fieldtype == "Link":
		out["title_field"] = _title_field(df.options)
		out["filters"] = {**_link_filters(df), **config.get("filters", {}).get(key, {})} or None
		out["link_by"] = config.get("link_by", {}).get(key)
		out["filters_when"] = config.get("filters_when", {}).get(key)
		out["fetch"] = config.get("fetch", {}).get(key)
		meta = frappe.get_meta(df.options)
		if df.options != "User" and meta.search_fields:
			names = [x.strip() for x in meta.search_fields.split(",")]
			text = {"Data", "Small Text", "Text"}
			out["search"] = [
				n
				for n in names
				if n != meta.title_field and meta.has_field(n) and meta.get_field(n).fieldtype in text
			]
	if config.get("hide_options", {}).get(key):
		out["hide_options"] = config["hide_options"][key]
	allowed, dropped = config.get("hide_unless", {}).get(key) or (None, None)
	if allowed and not allowed():
		out["hide_options"] = ("", dropped)
	if config.get("lock", {}).get(key):
		out["lock_when"] = config["lock"][key]
		out["lock_new"] = key in config.get("lock_new", ())
	return out


def _fields(doctype, config):
	"""Các trường theo thứ tự form, gom theo mục; trường chỉ đọc vẫn trả để hiện."""
	sections, current, depends = [], {"label": "", "fields": []}, None
	for df in frappe.get_meta(doctype).fields:
		if df.fieldtype in ("Section Break", "Tab Break"):
			current, depends = (
				{"label": strip_codes(_(df.label)) if df.label else "", "fields": []},
				df.depends_on,
			)
			sections.append(current)
			continue
		if not sections:
			sections.append(current)
		if df.fieldtype in LAYOUT or df.hidden or df.fieldname in config.get("skip", ()):
			continue
		f = _field(df, config, depends)
		if df.fieldtype in TABLES:
			f["fieldtype"] = "Table"  # ô chọn nhiều của Desk cũng là bảng con
			child = frappe.get_meta(df.options)
			near = {k: config[k] for k in ("filters", "link_by", "filters_when", "fetch") if k in config}
			f["columns"] = [
				_field(c, near, table=df.fieldname)
				for c in child.fields
				if c.fieldtype not in LAYOUT and not c.hidden
			]
		current["fields"].append(f)
	return [s for s in sections if s["fields"]]


def _all_fields(sections):
	return [f for s in sections for f in s["fields"]]


def _values(doc, fields):
	out = {}
	for f in fields:
		if f["fieldtype"] == "Table":
			names = [c["fieldname"] for c in f["columns"]]
			out[f["fieldname"]] = [
				{"name": r.name, **{n: r.get(n) for n in names}} for r in doc.get(f["fieldname"]) or []
			]
		elif f["fieldtype"] == "Password":
			out[f["fieldname"]] = None  # không bao giờ trả khóa, kể cả dạng che (NFR-SEC-004)
			f["has_value"] = bool(doc.get_password(f["fieldname"], raise_exception=False))
		else:
			out[f["fieldname"]] = doc.get(f["fieldname"])
	return out


def _titles(values, fields):
	"""{DocType: {mã: tên}} cho mọi trường liên kết đang có giá trị trên bản ghi."""
	wanted = {}

	def collect(f, row):
		value = row.get(f["fieldname"])
		if value and f["fieldtype"] == "Link" and f.get("title_field"):
			wanted.setdefault(f["options"], set()).add(value)

	for f in fields:
		if f["fieldtype"] == "Table":
			for row in values[f["fieldname"]]:
				for c in f["columns"]:
					collect(c, row)
		else:
			collect(f, values)
	return {
		dt: dict(frappe.get_all(dt, {"name": ["in", list(names)]}, ["name", _title_field(dt)], as_list=True))
		for dt, names in wanted.items()
	}


@frappe.whitelist()
def get_form(doctype, name=None, copy_from=None):
	"""Cấu trúc form và giá trị của một bản ghi (bỏ trống `name`: bản ghi mới, `copy_from`: nhân bản)."""
	config = _config(doctype)
	meta = frappe.get_meta(doctype)
	if meta.issingle:
		name = doctype
	if name:
		if not frappe.db.exists(doctype, name) and not meta.issingle:
			frappe.throw(_("Không tìm thấy {0}").format(name), frappe.DoesNotExistError)
		doc = frappe.get_doc(doctype, name)
		if not frappe.has_permission(doctype, "read", doc=doc):
			frappe.throw(_("Bạn không có quyền xem bản ghi này"), frappe.PermissionError)
		frozen = bool(config.get("frozen") and config["frozen"](name))
		can_write = not frozen and bool(frappe.has_permission(doctype, "write", doc=doc))
	else:
		_check_create(doctype, config)
		doc, can_write, frozen = frappe.new_doc(doctype), True, False
		if copy_from:
			source = frappe.get_doc(doctype, copy_from)
			if not frappe.has_permission(doctype, "read", doc=source):
				frappe.throw(_("Bạn không có quyền xem bản ghi này"), frappe.PermissionError)
			doc = frappe.copy_doc(source)
	sections = _fields(doctype, config)
	fields = _all_fields(sections)
	values = _values(doc, fields)
	return {
		"doctype": doctype,
		"name": name or None,
		"title": (doc.get(meta.title_field) if meta.title_field else None) or name or "",
		"modified": str(doc.modified) if name and doc.modified else None,
		"can_write": can_write,
		"frozen": frozen,
		"can_create": bool(
			config.get("create", True) and not meta.issingle and frappe.has_permission(doctype, "create")
		),
		"can_delete": bool(
			name and not meta.issingle and not frozen and frappe.has_permission(doctype, "delete", doc=doc)
		),
		"sections": sections,
		"values": values,
		"titles": _titles(values, fields),
	}


@frappe.whitelist()
def get_frozen(doctype, names):
	"""{mã: đang khóa sửa} cho cột tình trạng của danh sách (N16): cùng điều kiện với `frozen` của form."""
	frozen = _config(doctype).get("frozen")
	names = frappe.parse_json(names) if isinstance(names, str) else names
	readable = frappe.get_list(doctype, {"name": ["in", names or [""]]}, pluck="name", limit_page_length=0)
	return {n: bool(frozen and frozen(n)) for n in readable}


def _check_create(doctype, config):
	if not config.get("create", True) or not frappe.has_permission(doctype, "create"):
		frappe.throw(_("Bạn không có quyền thêm bản ghi này"), frappe.PermissionError)


def _cast(f, value):
	"""Ép kiểu số trước `validate` của controller; ô trống giữ None để ràng buộc bắt buộc vẫn báo."""
	if value in (None, ""):
		return None
	if f["fieldtype"] in ("Int", "Check"):
		return cint(value)
	return flt(value) if f["fieldtype"] in ("Float", "Currency", "Percent") else value


def _set_rows(doc, f, rows):
	"""Giữ dòng cũ theo `name` (không mất trường ẩn), thêm dòng mới, bỏ dòng không còn trong danh sách."""
	allowed = {c["fieldname"]: c for c in f["columns"] if c["editable"]}
	old = {r.name: r for r in doc.get(f["fieldname"]) or []}
	out = []
	for row in rows or []:
		values = {k: _cast(c, row[k]) for k, c in allowed.items() if k in row}
		current = old.get(row.get("name"))
		if current:
			current.update(values)
			out.append(current)
		else:
			out.append(values)
	doc.set(f["fieldname"], out)


@frappe.whitelist()
def save_form(doctype, values, name=None, modified=None):
	"""Ghi các trường được sửa rồi `save()`/`insert()` dưới quyền người gọi."""
	config = _config(doctype)
	values = frappe.parse_json(values) or {}
	single = frappe.get_meta(doctype).issingle
	if single:
		name = doctype
	if name:
		doc = frappe.get_doc(doctype, name)
		if not frappe.has_permission(doctype, "write", doc=doc):
			frappe.throw(_("Bạn không có quyền sửa bản ghi này"), frappe.PermissionError)
		if modified and doc.modified and str(doc.modified) != str(modified):
			frappe.throw(_("Bản ghi vừa được người khác sửa. Tải lại rồi sửa tiếp."))
	else:
		_check_create(doctype, config)
		doc = frappe.new_doc(doctype)
	for f in _all_fields(_fields(doctype, config)):
		if not f["editable"] or f["fieldname"] not in values or (name and not single and f["set_only_once"]):
			continue
		if f["fieldtype"] == "Table":
			_set_rows(doc, f, values[f["fieldname"]])
		elif f["fieldtype"] == "Password":
			# null: giữ khóa đang lưu; chuỗi rỗng: xóa khóa
			if values[f["fieldname"]] is not None:
				doc.set(f["fieldname"], str(values[f["fieldname"]]).strip())
		else:
			doc.set(f["fieldname"], _cast(f, values[f["fieldname"]]))
	try:
		doc.save() if name else doc.insert()
	except frappe.PermissionError as e:
		if getattr(e, "shows_message", False):
			raise
		frappe.clear_messages()
		frappe.throw(
			_("Bạn không có quyền ghi bản ghi này. Dữ liệu của khoa nào thì chỉ người của khoa đó sửa được."),
			frappe.PermissionError,
		)
	return {"name": doc.name}


@frappe.whitelist()
def delete_record(doctype, name):
	"""Xóa một bản ghi danh mục: quyền xóa, `on_trash` và kiểm liên kết do Frappe thực hiện như trên Desk."""
	_config(doctype)
	if frappe.get_meta(doctype).issingle:
		frappe.throw(_("Không xóa được bản ghi này"), frappe.PermissionError)
	doc = frappe.get_doc(doctype, name)
	if not frappe.has_permission(doctype, "delete", doc=doc):
		frappe.throw(_("Bạn không có quyền xóa bản ghi này"), frappe.PermissionError)
	frappe.delete_doc(doctype, name)
	return {"deleted": name}


# ---- người dùng (NC Admin không đọc được DocType User) -------------------------------------------------------


def _user_rows(filters, or_filters=None, limit=0):
	return frappe.get_all(
		"User",
		{"enabled": 1, "user_type": "System User", **filters},
		["name", "full_name"],
		or_filters=or_filters,
		order_by="full_name asc",
		limit_page_length=limit,
	)


@frappe.whitelist()
def search_users(txt=""):
	"""Người dùng để chọn trưởng khoa, thư ký hội đồng, gán khoa: chỉ NC Admin."""
	scope.assert_can_assign()
	like = f"%{(txt or '').strip()}%"
	return _user_rows(
		{"name": ["not in", ["Administrator", "Guest"]]},
		[["name", "like", like], ["full_name", "like", like]],
		SEARCH_LIMIT,
	)


@frappe.whitelist()
def department_users(department):
	"""Người dùng được gán vào một khoa, kèm tên: chỉ NC Admin."""
	scope.assert_can_assign()
	names = frappe.get_all(
		"User Permission", {"allow": scope.DEPARTMENT, "for_value": department}, pluck="user"
	)
	return _user_rows({"name": ["in", names or [""]]})
