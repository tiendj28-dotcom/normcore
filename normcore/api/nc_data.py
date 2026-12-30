"""Danh sách và bản ghi dùng chung của /nc cho mọi DocType Normcore (NORM-115 T62, AMD-NORM115-06).

Thay các tiện ích sẵn có của Desk: bộ lọc, chọn cột, xuất Excel, xóa và sửa nhiều dòng, xem mọi trường, lịch sử sửa,
bình luận, tệp đính kèm, giao việc, thẻ, đánh dấu quan tâm. Dữ liệu ghi vào đúng bảng của Frappe nên Desk đọc được.
Quyền luôn do Frappe kiểm (không cấp thêm); NC Auditor không ghi được gì kể cả bình luận (FR-ACC-007).
"""

import json
from html import unescape

import frappe
from frappe import _
from frappe.utils import cint, strip_html

from normcore.api import nc_form
from normcore.core.nc_personas import is_read_only

LAYOUT = nc_form.LAYOUT
SYSTEM_FIELDS = (
	# (trường, nhãn, kiểu, tùy chọn): cột hệ thống mà danh sách Desk cho lọc, sắp xếp
	("name", "Mã bản ghi", "Data", None),
	("creation", "Ngày tạo", "Datetime", None),
	("modified", "Sửa lần cuối", "Datetime", None),
	("owner", "Người tạo", "Link", "User"),
	("_user_tags", "Thẻ", "Data", None),
	("_assign", "Người được giao", "Data", None),
	("_liked_by", "Người quan tâm", "Data", None),
)
# Bộ lọc bày sẵn thêm ngoài "In Standard Filter" của DocType (kể cả trường bảng con), như nút lọc trên danh sách Desk.
MORE_FILTERS = {
	"NC Technical Service": ("departments.department",),
	"NC AI Log": ("purpose", "status", "user", "prompt_template", "ref_doctype", "ref_name"),
	"NC Legal Document": ("doc_type", "index_status"),
}
EXPORT_LIMIT = 50000
BULK_LIMIT = 500
VERSION_LIMIT = 30
USER_LIMIT = 20


# ---- kiểm loại dữ liệu và quyền -------------------------------------------------------------------------------


def _names():
	return frappe.get_all(
		"DocType", {"name": ["like", "NC %"], "istable": 0}, ["name", "module", "issingle"], order_by="name"
	)


def _meta(doctype):
	"""Chỉ DocType cha của Normcore mà người gọi đọc được."""
	if not str(doctype or "").startswith("NC ") or not frappe.db.exists(
		"DocType", {"name": doctype, "istable": 0}
	):
		frappe.throw(_("Loại dữ liệu này không xem được ở đây"), frappe.PermissionError)
	if not frappe.has_permission(doctype, "read"):
		frappe.throw(_("Bạn không có quyền xem loại dữ liệu này"), frappe.PermissionError)
	return frappe.get_meta(doctype)


def _doc(doctype, name, ptype="read"):
	_meta(doctype)
	if not frappe.db.exists(doctype, name) and not frappe.get_meta(doctype).issingle:
		frappe.throw(_("Không tìm thấy {0}").format(name), frappe.DoesNotExistError)
	doc = frappe.get_doc(doctype, name)
	if not frappe.has_permission(doctype, ptype, doc=doc):
		frappe.throw(_("Bạn không có quyền với bản ghi này"), frappe.PermissionError)
	return doc


def _viewer_only():
	return frappe.session.user != "Administrator" and is_read_only(frappe.get_roles())


def _act(doctype, name, ptype="read"):
	"""Bản ghi để ghi chép kèm theo (bình luận, giao việc…): như Desk, trừ NC Auditor chỉ được xem."""
	doc = _doc(doctype, name, ptype)
	if _viewer_only():
		frappe.throw(_("Vai trò của bạn chỉ được xem"), frappe.PermissionError)
	return doc


@frappe.whitelist()
def get_doctypes():
	"""Mọi loại dữ liệu Normcore người gọi đọc được, cho màn "Dữ liệu"."""
	return [
		{"doctype": d.name, "label": _(d.name), "module": _(d.module), "single": cint(d.issingle)}
		for d in _names()
		if frappe.has_permission(d.name, "read")
	]


# ---- danh sách -------------------------------------------------------------------------------------------------


def _column(df, table=None):
	out = {
		"fieldname": f"{table.fieldname}.{df.fieldname}" if table else df.fieldname,
		"label": f"{_(table.label)}: {_(df.label)}" if table else _(df.label or df.fieldname),
		"fieldtype": df.fieldtype,
		"options": df.options if df.fieldtype in ("Link", "Select") else None,
		"money": df.fieldtype == "Currency" or df.fieldname in nc_form.MONEY,
	}
	if df.fieldtype == "Link":
		out["title_field"] = nc_form._title_field(df.options)
	return out


def _visible(meta):
	return [
		df
		for df in meta.fields
		if df.fieldtype not in LAYOUT and df.fieldtype != "Password" and not df.hidden and df.label
	]


@frappe.whitelist()
def get_list_spec(doctype):
	"""Bộ lọc chuẩn, cột, trường và quyền của một danh sách, đọc từ định nghĩa DocType như Desk."""
	meta = _meta(doctype)
	plain = [df for df in _visible(meta) if df.fieldtype not in nc_form.TABLES]
	children = [
		_column(c, df)
		for df in _visible(meta)
		if df.fieldtype in nc_form.TABLES
		for c in _visible(frappe.get_meta(df.options))
		if c.fieldtype not in nc_form.TABLES
	]
	system = [
		{
			"fieldname": f,
			"label": label,
			"fieldtype": t,
			"options": o,
			"title_field": "full_name" if o == "User" else None,
		}
		for f, label, t, o in SYSTEM_FIELDS
	]
	config = nc_form.FORMS.get(doctype)
	editable = []
	if config is not None and not meta.issingle and frappe.has_permission(doctype, "write"):
		editable = [
			f
			for f in nc_form._all_fields(nc_form._fields(doctype, config))
			if f["editable"] and not f["set_only_once"] and f["fieldtype"] not in ("Table", "Password")
		]
	return {
		"doctype": doctype,
		"label": _(doctype),
		"title_field": meta.title_field,
		"sort": f"{meta.sort_field or 'modified'} {(meta.sort_order or 'desc').lower()}".split(",")[0],
		"columns": [df.fieldname for df in plain if df.in_list_view],
		"standard": list(
			dict.fromkeys(
				[df.fieldname for df in plain if df.in_standard_filter] + list(MORE_FILTERS.get(doctype, ()))
			)
		),
		"fields": [_column(df) for df in plain] + system,
		"child_fields": children,
		"editable": editable,
		"can_create": not meta.issingle and bool(frappe.has_permission(doctype, "create")),
		"can_export": bool(frappe.has_permission(doctype, "export")),
		"can_delete": bool(frappe.has_permission(doctype, "delete")),
	}


@frappe.whitelist()
def find_by_child(doctype, fieldname, operator, value):
	"""Mã bản ghi có dòng bảng con thỏa điều kiện, ví dụ dịch vụ có khoa thực hiện là X."""
	meta = _meta(doctype)
	table, _dot, child = str(fieldname).partition(".")
	df = meta.get_field(table)
	if not df or df.fieldtype not in nc_form.TABLES or not frappe.get_meta(df.options).get_field(child):
		frappe.throw(_("Trường lọc không hợp lệ"))
	if operator not in ("=", "!=", "like", ">=", "<=", "is"):
		frappe.throw(_("Điều kiện lọc không hợp lệ"))
	parents = set(
		frappe.get_all(
			df.options,
			[["parenttype", "=", doctype], [child, operator, value]],
			pluck="parent",
			distinct=True,
		)
	)
	return [n for n in frappe.get_list(doctype, pluck="name", limit_page_length=0) if n in parents]


@frappe.whitelist()
def export_xlsx(doctype, fields, filters=None, or_filters=None, order_by=None, names=None):
	"""Tải danh sách đang lọc ra Excel: đúng cột, đúng bộ lọc, đúng quyền `export` của vai trò."""
	meta = _meta(doctype)
	if not frappe.has_permission(doctype, "export"):
		frappe.throw(_("Bạn không có quyền xuất loại dữ liệu này"), frappe.PermissionError)
	allowed = {c["fieldname"]: c for c in [_column(df) for df in _visible(meta)]}
	allowed.update({f: {"fieldname": f, "label": la, "fieldtype": t} for f, la, t, _o in SYSTEM_FIELDS})
	cols = [
		allowed[f]
		for f in dict.fromkeys(frappe.parse_json(fields) or [])
		if f in allowed and f != "name" and allowed[f]["fieldtype"] not in nc_form.TABLES
	]
	where = _filter_list(frappe.parse_json(filters))
	if names:
		where.append(["name", "in", frappe.parse_json(names)])
	rows = frappe.get_list(
		doctype,
		filters=where,
		or_filters=frappe.parse_json(or_filters) or None,
		fields=["name", *[c["fieldname"] for c in cols]],
		order_by=order_by or "modified desc",
		limit_page_length=EXPORT_LIMIT,
	)
	titles = _link_titles(rows, cols)
	head = [_("Mã bản ghi")]
	for c in cols:
		head += (
			[c["label"], _("Tên {0}").format(c["label"].lower())]
			if c["fieldname"] in titles
			else [c["label"]]
		)
	data = [head]
	for r in rows:
		line = [r.name]
		for c in cols:
			v = r.get(c["fieldname"])
			line.append((_("Có") if cint(v) else _("Không")) if c["fieldtype"] == "Check" else v)
			if c["fieldname"] in titles:
				line.append(titles[c["fieldname"]].get(v) or "")
		data.append(line)
	frappe.response["filename"] = f"{_(doctype)} {frappe.utils.now_datetime():%Y-%m-%d %H%M}.xlsx"
	frappe.response["filecontent"] = _xlsx(data, _(doctype))
	frappe.response["type"] = "binary"


def _filter_list(filters):
	if isinstance(filters, dict):
		return [[k, *(v if isinstance(v, list | tuple) else ["=", v])] for k, v in filters.items()]
	return list(filters or [])


def _link_titles(rows, cols):
	out = {}
	for c in cols:
		if c["fieldtype"] != "Link" or not c.get("title_field"):
			continue
		codes = {r.get(c["fieldname"]) for r in rows} - {None, ""}
		out[c["fieldname"]] = _titles(c["options"], c["title_field"], codes)
	return out


def _titles(doctype, title_field, codes):
	if not codes:
		return {}
	return dict(
		frappe.get_all(doctype, {"name": ["in", list(codes)]}, ["name", title_field], as_list=True, limit=0)
	)


def _xlsx(data, sheet):
	from io import BytesIO

	from openpyxl import Workbook
	from openpyxl.styles import Font

	wb = Workbook()
	ws = wb.active
	ws.title = sheet[:31].replace("/", " ")
	for i, line in enumerate(data, 1):
		for j, v in enumerate(line, 1):
			cell = ws.cell(i, j)
			if isinstance(v, str):
				cell.value = strip_html(v) if "<" in v else v
				cell.data_type = "s"  # chữ bắt đầu bằng "=" vẫn là chữ, không thành công thức
			else:
				cell.value = v
			if i == 1:
				cell.font = Font(bold=True)
	for j, _v in enumerate(data[0], 1):
		width = max((len(str(line[j - 1] or "")) for line in data[:200]), default=10)
		ws.column_dimensions[ws.cell(1, j).column_letter].width = min(max(width + 2, 10), 60)
	ws.freeze_panes = "A2"
	buf = BytesIO()
	wb.save(buf)
	return buf.getvalue()


def _each(names, fn):
	"""Làm từng dòng trong điểm lưu riêng: dòng lỗi không làm hỏng dòng khác. Trả {errors}."""
	names = list(dict.fromkeys(frappe.parse_json(names) or []))
	if len(names) > BULK_LIMIT:
		frappe.throw(_("Mỗi lần làm tối đa {0} dòng").format(BULK_LIMIT))
	errors = []
	for name in names:
		frappe.db.savepoint("nc_bulk")
		n_msgs = len(frappe.local.message_log or [])
		try:
			fn(name)
		except Exception as e:
			frappe.db.rollback(save_point="nc_bulk")
			if not isinstance(e, frappe.ValidationError | frappe.PermissionError):
				frappe.log_error(title="nc_data: lỗi khi làm nhiều dòng")
			del frappe.local.message_log[n_msgs:]
			errors.append({"name": name, "message": strip_html(str(e)) or _("Không làm được")})
	return {"errors": errors}


@frappe.whitelist()
def bulk_delete(doctype, names):
	"""Xóa nhiều dòng: từng dòng kiểm quyền xóa, `on_trash` và liên kết như xóa một dòng."""
	_meta(doctype)

	def one(name):
		if frappe.get_meta(doctype).issingle:
			frappe.throw(_("Không xóa được bản ghi này"), frappe.PermissionError)
		_doc(doctype, name, "delete")
		frappe.delete_doc(doctype, name)

	return _each(names, one)


@frappe.whitelist()
def bulk_update(doctype, names, fieldname, value=None):
	"""Đặt một trường cho nhiều dòng; đi qua `save_form` nên đủ ràng buộc và phạm vi khoa."""
	allowed = {f["fieldname"] for f in get_list_spec(doctype)["editable"]}
	if fieldname not in allowed:
		frappe.throw(_("Không sửa được trường này cho nhiều dòng"), frappe.PermissionError)
	frozen = nc_form.FORMS[doctype].get("frozen")

	def one(name):
		if frozen and frozen(name):
			frappe.throw(_("Bản ghi đã khóa nên không sửa được"))
		nc_form.save_form(doctype, {fieldname: value}, name)

	return _each(names, one)


# ---- một bản ghi -----------------------------------------------------------------------------------------------


@frappe.whitelist()
def get_record(doctype, name=None):
	"""Mọi trường của một bản ghi, chỉ đọc: dùng cho loại dữ liệu sửa ở màn nghiệp vụ riêng."""
	meta = _meta(doctype)
	doc = _doc(doctype, doctype if meta.issingle else name)
	sections = nc_form._fields(doctype, nc_form.FORMS.get(doctype, {}))
	fields = nc_form._all_fields(sections)
	for f in fields:
		f["editable"] = False
	values = nc_form._values(doc, fields)
	return {
		"doctype": doctype,
		"label": _(doctype),
		"name": doc.name,
		"title": (doc.get(meta.title_field) if meta.title_field else None) or doc.name,
		"sections": sections,
		"values": values,
		"titles": nc_form._titles(values, fields),
		"can_print": bool(frappe.has_permission(doctype, "print", doc=doc)),
		"owner": frappe.utils.get_fullname(doc.owner),
		"creation": str(doc.creation or ""),
		"modified_by": frappe.utils.get_fullname(doc.modified_by),
		"modified": str(doc.modified or ""),
	}


def _text(v):
	"""Giá trị thành chữ thường: bỏ thẻ HTML, đổi &lt; về ký tự gốc (giao diện tự thoát ký tự khi hiện)."""
	if v in (None, ""):
		return ""
	return unescape(strip_html(str(v)) if "<" in str(v) else str(v))


def _change(meta, change):
	"""[trường, cũ, mới] của Version → nhãn và giá trị đọc được; bỏ trường ẩn và mật khẩu."""
	df = meta.get_field(change[0])
	if not df or df.hidden or df.fieldtype in ("Password", *LAYOUT):
		return None
	old, new = change[1], change[2]
	if df.fieldtype == "Check":
		old, new = (_("Có") if cint(v) else _("Không") for v in (old, new))
	return {"label": _(df.label or df.fieldname), "old": _text(old), "new": _text(new)}


def _history(meta, data):
	data = json.loads(data or "{}")
	items = [_change(meta, c) for c in data.get("changed") or []]
	for table, idx, _row, changes in data.get("row_changed") or []:
		df = meta.get_field(table)
		if not df:
			continue
		for c in changes:
			item = _change(frappe.get_meta(df.options), c)
			if item:
				items.append({**item, "label": f"{_(df.label)} {cint(idx) + 1}: {item['label']}"})
	for key, word in (("added", _("Thêm dòng")), ("removed", _("Bỏ dòng"))):
		for table, row in data.get(key) or []:
			df = meta.get_field(table)
			if not df:
				continue
			child = frappe.get_meta(df.options)
			shown = [
				f"{_(c.label)}: {_text(row.get(c.fieldname))}"
				for c in _visible(child)
				if row.get(c.fieldname) not in (None, "", 0)
			]
			text = "; ".join(shown[:8])
			items.append(
				{
					"label": f"{_(df.label)}: {word.lower()}",
					"old": text if key == "removed" else "",
					"new": text if key == "added" else "",
				}
			)
	return [i for i in items if i]


@frappe.whitelist()
def get_activity(doctype, name, start=0):
	"""Bình luận, tệp đính kèm, người được giao, thẻ và lịch sử sửa của một bản ghi."""
	doc = _doc(doctype, name)
	meta = frappe.get_meta(doctype)
	ref = {"reference_doctype": doctype, "reference_name": doc.name}
	versions = frappe.get_all(
		"Version",
		{"ref_doctype": doctype, "docname": doc.name},
		["name", "owner", "creation", "data"],
		order_by="creation desc",
		limit_start=cint(start),
		limit_page_length=VERSION_LIMIT + 1,
	)
	comments = frappe.get_all(
		"Comment",
		{**ref, "comment_type": "Comment"},
		["name", "owner", "content", "creation"],
		order_by="creation desc",
	)
	files = frappe.get_all(
		"File",
		{"attached_to_doctype": doctype, "attached_to_name": doc.name, "is_folder": 0},
		["name", "file_name", "file_url", "owner", "creation"],
		order_by="creation desc",
	)
	todos = frappe.get_all(
		"ToDo",
		{"reference_type": doctype, "reference_name": doc.name, "status": "Open"},
		["name", "allocated_to", "assigned_by", "description", "date"],
		order_by="creation asc",
	)
	user = frappe.session.user
	likes = frappe.parse_json(doc.get("_liked_by") or "[]") or []
	full = frappe.utils.get_fullname
	acting = not _viewer_only()
	return {
		"history": [
			{"by": full(v.owner), "at": str(v.creation), "items": _history(meta, v.data)}
			for v in versions[:VERSION_LIMIT]
		],
		"more": len(versions) > VERSION_LIMIT,
		"created": {"by": full(doc.owner), "at": str(doc.creation or "")},
		"comments": [
			{
				"name": c.name,
				"by": full(c.owner),
				"at": str(c.creation),
				"text": _text((c.content or "").replace("<br>", "\n")),
				"mine": acting and c.owner == user,
			}
			for c in comments
		],
		"files": files,
		"assignments": [
			{
				**t,
				"to": full(t.allocated_to),
				"by": full(t.assigned_by) if t.assigned_by else "",
				"description": _text(t.description),
				"mine": acting and user in (t.allocated_to, t.assigned_by, "Administrator"),
			}
			for t in todos
		],
		"tags": [t for t in (doc.get("_user_tags") or "").split(",") if t],
		"liked": user in likes,
		"likes": [full(u) for u in likes],
		"can_act": acting,
		"can_write": acting and bool(frappe.has_permission(doctype, "write", doc=doc)),
		"can_print": bool(frappe.has_permission(doctype, "print", doc=doc)) and not meta.issingle,
	}


@frappe.whitelist()
def add_comment(doctype, name, text):
	doc = _act(doctype, name)
	text = strip_html(text or "").strip()
	if not text:
		frappe.throw(_("Chưa nhập nội dung"))
	content = frappe.utils.escape_html(text).replace("\n", "<br>")
	return doc.add_comment("Comment", content).name


@frappe.whitelist()
def delete_comment(comment):
	"""Chỉ xóa bình luận của chính mình."""
	c = frappe.get_doc("Comment", comment)
	_act(c.reference_doctype, c.reference_name)
	if c.comment_type != "Comment" or c.owner != frappe.session.user:
		frappe.throw(_("Chỉ xóa được bình luận của chính bạn"), frappe.PermissionError)
	frappe.delete_doc("Comment", comment, ignore_permissions=True)


@frappe.whitelist()
def attach_file(doctype, name, file_url):
	"""Gắn tệp người gọi vừa tải lên vào bản ghi; cần quyền sửa bản ghi."""
	_act(doctype, name, "write")
	found = frappe.get_all(
		"File",
		{"file_url": file_url, "owner": frappe.session.user, "attached_to_name": ["is", "not set"]},
		pluck="name",
		order_by="creation desc",
		limit=1,
	)
	if not found:
		frappe.throw(_("Không tìm thấy tệp vừa tải lên"))
	f = frappe.get_doc("File", found[0])
	f.attached_to_doctype, f.attached_to_name = doctype, name
	f.save(ignore_permissions=True)
	return f.name


@frappe.whitelist()
def remove_file(file):
	"""Gỡ tệp đính kèm chung. Tệp đang nằm trong một ô của bản ghi thì phải đổi ở ô đó."""
	f = frappe.get_doc("File", file)
	doc = _act(f.attached_to_doctype, f.attached_to_name, "write")
	if f.attached_to_field or f.file_url in [doc.get(d.fieldname) for d in doc.meta.fields]:
		frappe.throw(_("Tệp này đang dùng trong một ô của bản ghi, đổi tệp ở ô đó"))
	frappe.delete_doc("File", file, ignore_permissions=True)


@frappe.whitelist()
def search_people(doctype, name, txt=""):
	"""Người đọc được bản ghi này, để giao việc."""
	doc = _act(doctype, name)
	like = f"%{(txt or '').strip()}%"
	users = frappe.get_all(
		"User",
		{"enabled": 1, "user_type": "System User", "name": ["not in", ["Guest", "Administrator"]]},
		["name", "full_name"],
		or_filters=[["name", "like", like], ["full_name", "like", like]],
		order_by="full_name asc",
		limit_page_length=0,
	)
	out = []
	for u in users:
		if frappe.has_permission(doctype, "read", doc=doc, user=u.name):
			out.append(u)
			if len(out) == USER_LIMIT:
				break
	return out


@frappe.whitelist()
def assign(doctype, name, user, description=None, date=None):
	"""Giao việc (ToDo của Frappe). Không chia sẻ thêm quyền: người nhận phải tự đọc được bản ghi."""
	from normcore.core import notify

	doc = _act(doctype, name)
	if not frappe.db.get_value("User", user, "enabled") or not frappe.has_permission(
		doctype, "read", doc=doc, user=user
	):
		frappe.throw(_("Người này không xem được bản ghi nên không giao được"))
	key = {"reference_type": doctype, "reference_name": doc.name, "allocated_to": user, "status": "Open"}
	if frappe.db.exists("ToDo", key):
		frappe.throw(_("Người này đang được giao bản ghi này rồi"))
	text = strip_html(description or "").strip() or _("Xem {0} {1}").format(_(doctype), doc.name)
	todo = frappe.get_doc(
		{
			"doctype": "ToDo",
			**key,
			"description": frappe.utils.escape_html(text),
			"date": date or None,
			"assigned_by": frappe.session.user,
		}
	).insert(ignore_permissions=True)
	who = frappe.utils.get_fullname(frappe.session.user)
	notify.notify([user], _("{0} giao việc: {1}").format(who, text)[:140], doctype, doc.name)
	return todo.name


@frappe.whitelist()
def close_assignment(todo, cancel=0):
	"""Người được giao báo xong; người giao báo xong hoặc hủy."""
	t = frappe.get_doc("ToDo", todo)
	_act(t.reference_type, t.reference_name)
	if frappe.session.user not in (t.allocated_to, t.assigned_by, "Administrator"):
		frappe.throw(_("Chỉ người giao hoặc người được giao mới đóng được việc này"), frappe.PermissionError)
	t.status = "Cancelled" if cint(cancel) else "Closed"
	t.save(ignore_permissions=True)


@frappe.whitelist()
def set_tag(doctype, name, tag, remove=0):
	"""Gắn hoặc gỡ thẻ; cần quyền sửa bản ghi như Desk."""
	from frappe.desk.doctype.tag.tag import DocTags

	_act(doctype, name, "write")
	tag = strip_html(tag or "").replace(",", " ").strip()[:60]
	if not tag:
		frappe.throw(_("Chưa nhập tên thẻ"))
	tags = DocTags(doctype)
	tags.remove(name, tag) if cint(remove) else tags.add(name, tag)


@frappe.whitelist()
def toggle_like(doctype, name, add=1):
	from frappe.desk.like import _toggle_like

	_act(doctype, name)
	_toggle_like(doctype, name, "Yes" if cint(add) else "No")


@frappe.whitelist()
def my_assignments():
	"""Việc đang được giao cho người gọi trên bản ghi Normcore, cho chuông /nc."""
	rows = frappe.get_all(
		"ToDo",
		{"allocated_to": frappe.session.user, "status": "Open", "reference_type": ["like", "NC %"]},
		["name", "reference_type", "reference_name", "description", "date", "creation"],
		order_by="creation desc",
		limit_page_length=50,
	)
	return [{**r, "description": _text(r.description)} for r in rows]
