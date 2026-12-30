"""Người dùng, vai trò và ma trận quyền trên /nc (NORM-115 T61, AMD-NORM115-05; UC-017 bước 3).

NC Admin không có quyền trên DocType User nên hàm ở đây tự kiểm vai trò rồi ghi với `ignore_permissions`.
Chỉ đụng tới vai trò Normcore: không cấp, không gỡ System Manager; không sửa được tài khoản quản trị hệ thống.
"""

import frappe
from frappe import _
from frappe.utils import cint, validate_email_address

from normcore.core import permissions as scope
from normcore.core.readonly import READ_ONLY_ROLE, WRITE_PTYPES

SYSTEM = ("Administrator", "Guest")
PAGE = 50
PTYPES = ("read", "write", "create", "delete")


def _is_system_manager(user=None):
	user = user or frappe.session.user
	return user == "Administrator" or "System Manager" in frappe.get_roles(user)


def _nc_roles():
	return frappe.get_all("Role", {"name": ["like", "NC %"], "disabled": 0}, pluck="name", order_by="name")


def _target(name):
	"""Tài khoản được phép sửa: có thật, không phải tài khoản hệ thống; System Manager chỉ do System Manager sửa."""
	if name in SYSTEM or not frappe.db.exists("User", name):
		frappe.throw(_("Không tìm thấy người dùng {0}").format(name), frappe.DoesNotExistError)
	if _is_system_manager(name) and not _is_system_manager():
		frappe.throw(
			_("{0} là tài khoản quản trị hệ thống, chỉ quản trị hệ thống sửa được").format(name),
			frappe.PermissionError,
		)
	return frappe.get_doc("User", name)


@frappe.whitelist()
def list_users(txt="", role=None, enabled=None, start=0):
	"""Danh sách tài khoản kèm vai trò Normcore và khoa được gán: chỉ NC Admin."""
	scope.assert_can_assign()
	filters = {"name": ["not in", SYSTEM], "user_type": "System User"}
	if role:
		holders = frappe.get_all("Has Role", {"role": role, "parenttype": "User"}, pluck="parent")
		filters["name"] = ["in", [u for u in holders if u not in SYSTEM] or [""]]
	if enabled not in (None, ""):
		filters["enabled"] = cint(enabled)
	like = f"%{(txt or '').strip()}%"
	matched = frappe.get_all(
		"User",
		filters,
		["name", "full_name", "enabled", "last_active"],
		or_filters=[["name", "like", like], ["full_name", "like", like]],
		order_by="full_name asc, name asc",
	)
	rows = matched[cint(start) : cint(start) + PAGE]
	names = [r.name for r in rows] or [""]
	roles, departments = {}, {}
	for h in frappe.get_all(
		"Has Role",
		{"parent": ["in", names], "parenttype": "User", "role": ["like", "NC %"]},
		["parent", "role"],
		order_by="role",
	):
		roles.setdefault(h.parent, []).append(h.role)
	for p in frappe.get_all(
		"User Permission", {"user": ["in", names], "allow": scope.DEPARTMENT}, ["user", "for_value"]
	):
		departments.setdefault(p.user, []).append(p.for_value)
	for r in rows:
		r.roles = roles.get(r.name, [])
		r.departments = sorted(departments.get(r.name, []))
	return {"rows": rows, "total": len(matched), "roles": _nc_roles()}


@frappe.whitelist()
def get_user(name=None):
	scope.assert_can_assign()
	out = {"name": None, "full_name": "", "enabled": 1, "roles": [], "departments": [], "can_edit": True}
	if name:
		if name in SYSTEM or not frappe.db.exists("User", name):
			frappe.throw(_("Không tìm thấy người dùng {0}").format(name), frappe.DoesNotExistError)
		doc = frappe.get_doc("User", name)
		depts = sorted(scope.get_user_departments(name))
		titles = dict(
			frappe.get_all(
				"NC Department", {"name": ["in", depts or [""]]}, ["name", "department_name"], as_list=True
			)
		)
		out.update(
			name=doc.name,
			full_name=doc.full_name,
			enabled=doc.enabled,
			roles=[r.role for r in doc.roles if r.role.startswith("NC ")],
			departments=[{"name": d, "title": titles.get(d) or d} for d in depts],
			can_edit=_is_system_manager() or not _is_system_manager(name),
		)
	out["all_roles"] = _nc_roles()
	out["is_self"] = name == frappe.session.user
	return out


@frappe.whitelist()
def save_user(full_name, roles, name=None, email=None, enabled=1, new_password=None):
	"""Tạo hoặc sửa tài khoản: tên, bật tắt, vai trò Normcore. Vai trò khác của tài khoản giữ nguyên."""
	scope.assert_can_assign()
	full_name = (full_name or "").strip()
	if not full_name:
		frappe.throw(_("Nhập họ tên"))
	roles = set(frappe.parse_json(roles) or [])
	unknown = roles - set(_nc_roles())
	if unknown:
		frappe.throw(
			_("Vai trò không giao được ở đây: {0}").format(", ".join(sorted(unknown))), frappe.PermissionError
		)
	if name:
		doc = _target(name)
		if name == frappe.session.user:
			if not cint(enabled):
				frappe.throw(_("Không tự khóa tài khoản của chính mình"))
			if "NC Admin" not in roles and "NC Admin" in {r.role for r in doc.roles}:
				frappe.throw(_("Không tự bỏ vai trò Quản trị của chính mình"))
	else:
		email = (email or "").strip().lower()
		if not validate_email_address(email):
			frappe.throw(_("Email không hợp lệ"))
		if frappe.db.exists("User", email):
			frappe.throw(_("Đã có người dùng {0}").format(email))
		doc = frappe.new_doc("User")
		doc.update({"email": email, "send_welcome_email": 0, "user_type": "System User"})
	if full_name != (doc.full_name or ""):
		doc.update({"first_name": full_name, "middle_name": None, "last_name": None})
	doc.enabled = cint(enabled)
	kept = [r for r in doc.roles if not r.role.startswith("NC ") or r.role in roles]
	doc.set("roles", kept)
	for role in sorted(roles - {r.role for r in kept}):
		doc.append("roles", {"role": role})
	_set_password(doc, new_password)
	doc.flags.ignore_permissions = True
	doc.save() if name else doc.insert()
	return {"name": doc.name}


def _set_password(doc, new_password):
	if new_password:
		doc.new_password = new_password
		doc.logout_all_sessions = 1


@frappe.whitelist()
def reset_password(name, new_password):
	"""Đặt mật khẩu mới; độ mạnh do chính sách mật khẩu của site kiểm (NFR-SEC-002). Các phiên cũ bị thoát."""
	scope.assert_can_assign()
	doc = _target(name)
	if not (new_password or "").strip():
		frappe.throw(_("Nhập mật khẩu mới"))
	_set_password(doc, new_password)
	doc.flags.ignore_permissions = True
	doc.save()
	return {"name": doc.name}


# ---- ma trận quyền -------------------------------------------------------------------------------------------


def _matrix_doctypes():
	return frappe.get_all(
		"DocType",
		{
			"istable": 0,
			"module": ["in", frappe.get_all("Module Def", {"app_name": "normcore"}, pluck="name")],
		},
		pluck="name",
	)


@frappe.whitelist()
def get_permission_matrix():
	"""Quyền đang áp dụng của từng vai trò trên từng loại dữ liệu. Sửa được khi là quản trị hệ thống (như Desk)."""
	scope.assert_can_assign() if not _is_system_manager() else None
	roles = _nc_roles()
	rows = []
	for doctype in _matrix_doctypes():
		meta = frappe.get_meta(doctype)
		cells = {role: [] for role in roles}
		for p in meta.permissions:
			if p.role in cells and not cint(p.permlevel):
				cells[p.role] = sorted(
					{*cells[p.role], *[t for t in PTYPES if cint(p.get(t))]}, key=PTYPES.index
				)
		rows.append(
			{
				"doctype": doctype,
				"label": _(doctype),
				"cells": cells,
				"custom": bool(frappe.db.exists("Custom DocPerm", {"parent": doctype})),
			}
		)
	return {
		"roles": roles,
		"rows": sorted(rows, key=lambda r: r["label"]),
		"can_edit": _is_system_manager(),
	}


def _check_matrix_edit(doctype):
	if not _is_system_manager():
		frappe.throw(_("Chỉ quản trị hệ thống sửa được ma trận quyền"), frappe.PermissionError)
	if doctype not in _matrix_doctypes():
		frappe.throw(_("Chỉ sửa được quyền của dữ liệu Normcore"), frappe.PermissionError)


@frappe.whitelist()
def set_permission(doctype, role, ptype, value):
	"""Bật hoặc tắt một quyền; ghi bằng chính hàm của Permission Manager nên Desk và /nc dùng chung kết quả."""
	from frappe.core.page.permission_manager import permission_manager as pm

	_check_matrix_edit(doctype)
	if role not in _nc_roles() or ptype not in PTYPES:
		frappe.throw(_("Vai trò hoặc quyền không hợp lệ"))
	if role == READ_ONLY_ROLE and (ptype in WRITE_PTYPES or not cint(value)):
		frappe.throw(_("Kiểm soát nội bộ luôn chỉ đọc (FR-ACC-007)"))
	if not any(p.role == role and not cint(p.permlevel) for p in frappe.get_meta(doctype).permissions):
		pm.add(doctype, role, 0)
	if ptype != "read" and cint(value):
		pm.update(doctype, role, 0, "read", 1)
	pm.update(doctype, role, 0, ptype, cint(value))
	if ptype == "read" and not cint(value):
		for other in PTYPES[1:]:
			pm.update(doctype, role, 0, other, 0)
	frappe.clear_cache(doctype=doctype)
	return {"doctype": doctype}


@frappe.whitelist()
def reset_permissions(doctype):
	"""Trả quyền của một loại dữ liệu về mặc định của ứng dụng."""
	from frappe.core.page.permission_manager import permission_manager as pm

	_check_matrix_edit(doctype)
	pm.reset(doctype)
	frappe.clear_cache(doctype=doctype)
	return {"doctype": doctype}
