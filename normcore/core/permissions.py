"""Phạm vi theo khoa (FR-ACC-003, FR-ACC-006; architecture.md mục 8).

Khoa được gán của người dùng lưu bằng User Permission trên NC Department. Hai hook dưới đây
(`has_permission`, `permission_query_conditions`) áp phạm vi cho mọi DocType khai trong `SCOPE_RULES`;
DocType về sau chỉ thêm một tệp `core/scope_rules/<ten_doctype>.json` (NORM-37); `hooks.py` tự sinh hook từ đó.

Quy tắc (ASM-039, ASM-042, ASM-043):
- Chỉ áp cho quyền đến từ vai trò NC Clinician / NC Department Head. Vai trò khác của cùng người dùng
  cấp quyền thì quyền đó giữ nguyên (G4).
- Ghi (sửa, tạo, xóa...): chỉ bản ghi thuộc khoa được gán; chưa gán khoa nào thì không ghi được gì (G5).
- Đọc: bản ghi thuộc khoa được gán, hoặc bản ghi "công khai" theo `public_read` (quy trình "Đã ban hành").
"""

from dataclasses import dataclass, field

import frappe
from frappe import _

from normcore.core import readonly, scope_registry

DEPARTMENT = "NC Department"
SCOPED_ROLES = frozenset({"NC Clinician", "NC Department Head"})
# User Permission của khoa gán với applicable_for này: bộ lọc mặc định của Frappe (lọc đọc mọi DocType có
# Link tới NC Department, kể cả NC Department) không kích hoạt; phạm vi do hook ở đây quyết định.
UP_APPLICABLE_FOR = "NC Cost Center"
READ_TYPES = frozenset({"read", "select", "print", "email", "export", "report", "share"})


@dataclass(frozen=True)
class ScopeRule:
	department_field: str = "department"
	# {trường: giá trị}: bản ghi khớp thì mọi người có quyền đọc theo vai trò đều đọc được, kể cả khoa khác
	public_read: dict = field(default_factory=dict)
	# (trường Link, DocType đích): DocType không có trường khoa, khoa lấy từ bản ghi được Link tới (FEAT-032, ASM-032-01)
	via: tuple | None = None
	# (DocType con, trường khoa của dòng con): DocType cha không có trường khoa, khoa là tập khoa của các dòng con
	# (FEAT-030, ASM-030-06). Rule không có `child` chạy như cũ.
	child: tuple | None = None


# Dựng từ tệp normcore/core/scope_rules/*.json (NORM-37): thêm DocType = thêm một tệp, không sửa tệp này
SCOPE_RULES = {dt: ScopeRule(**rule) for dt, rule in scope_registry.load_scope_rules().items()}


def _doc_department(rule, doc):
	"""Khoa của bản ghi: trường khoa trực tiếp, hoặc (khi có `via`) khoa của bản ghi được Link tới."""
	if rule.via:
		link_field, link_doctype = rule.via
		target = doc.get(link_field)
		return frappe.db.get_value(link_doctype, target, rule.department_field) if target else None
	return doc.get(rule.department_field)


def _doc_departments(rule, doc):
	"""Tập khoa của bản ghi: một khoa (như `_doc_department`), hoặc khoa của mọi dòng con khi rule có `child`."""
	if rule.child:
		child_doctype, child_field = rule.child
		out = set()
		for table in frappe.get_meta(doc.doctype).get_table_fields():
			if table.options == child_doctype:
				out |= {r.get(child_field) for r in doc.get(table.fieldname) or [] if r.get(child_field)}
		return out
	dept = _doc_department(rule, doc)
	return {dept} if dept else set()


def get_user_departments(user=None):
	"""Tập mã khoa được gán cho người dùng (đọc thẳng CSDL: có hiệu lực ngay ở yêu cầu kế tiếp, FR-ACC-006)."""
	user = user or frappe.session.user
	return set(frappe.get_all("User Permission", {"user": user, "allow": DEPARTMENT}, pluck="for_value"))


def _is_scoped(doctype, ptype, user):
	"""True nếu quyền `ptype` của người dùng trên DocType chỉ đến từ NC Clinician / NC Department Head."""
	if user == "Administrator":
		return False
	roles = set(frappe.get_roles(user))
	if not roles & SCOPED_ROLES:
		return False
	key = "read" if ptype in READ_TYPES or not ptype else ptype
	for perm in frappe.get_meta(doctype).get("permissions") or []:
		if perm.role in roles and perm.role not in SCOPED_ROLES and not perm.permlevel and perm.get(key):
			return False  # vai trò khác cấp quyền: không hẹp lại (G4)
	return True


def has_permission(doc, ptype=None, user=None, debug=False):
	"""Hook `has_permission`: chỉ từ chối, không bao giờ cấp thêm.

	Trả True (không phải None) khi không chặn: Frappe v16 coi None là từ chối (NORM-76); v15 coi True như bỏ qua.
	"""
	rule = SCOPE_RULES.get(doc.doctype)
	user = user or frappe.session.user
	if not rule or not _is_scoped(doc.doctype, ptype, user):
		return True
	depts = get_user_departments(user)
	if rule.child:
		if _doc_departments(rule, doc) & depts:
			return True
		return bool(
			(not ptype or ptype in READ_TYPES)
			and rule.public_read
			and all(doc.get(k) == v for k, v in rule.public_read.items())
		)
	if not ptype or ptype in READ_TYPES:
		if _doc_department(rule, doc) in depts:
			return True
		if rule.public_read and all(doc.get(k) == v for k, v in rule.public_read.items()):
			return True
		return False
	if _doc_department(rule, doc) not in depts:
		return False
	if (
		not doc.is_new() and not rule.via
	):  # không chuyển bản ghi của khoa khác sang khoa mình bằng cách đổi trường khoa
		stored = frappe.db.get_value(doc.doctype, doc.name, rule.department_field)
		if stored and stored not in depts:
			return False
	return True


def permission_query_conditions(user=None, doctype=None):
	"""Hook `permission_query_conditions`: điều kiện SQL cho `frappe.get_list` / báo cáo."""
	rule = SCOPE_RULES.get(doctype)
	user = user or frappe.session.user
	if not rule or not _is_scoped(doctype, "read", user):
		return ""
	table = f"`tab{doctype}`"
	conds = []
	depts = sorted(get_user_departments(user))
	if depts:
		in_list = ", ".join(frappe.db.escape(d) for d in depts)
		if rule.child:
			child_doctype, child_field = rule.child
			conds.append(
				f"{table}.`name` in (select `parent` from `tab{child_doctype}` "
				f"where `parenttype` = {frappe.db.escape(doctype)} and `{child_field}` in ({in_list}))"
			)
		elif rule.via:
			link_field, link_doctype = rule.via
			conds.append(
				f"{table}.`{link_field}` in (select `name` from `tab{link_doctype}` "
				f"where `{rule.department_field}` in ({in_list}))"
			)
		else:
			conds.append(f"{table}.`{rule.department_field}` in ({in_list})")
	for key, value in rule.public_read.items():
		conds.append(f"{table}.`{key}` = {frappe.db.escape(value)}")
	return "(" + " or ".join(conds) + ")" if conds else "1=0"


def assert_can_assign(user=None):
	"""Chỉ NC Admin (hoặc Administrator) gán / bỏ gán khoa (FR-ACC-006, G3)."""
	user = user or frappe.session.user
	if user != "Administrator" and "NC Admin" not in frappe.get_roles(user):
		frappe.throw(_("Chỉ NC Admin được gán hoặc bỏ gán khoa cho người dùng"), frappe.PermissionError)


def assign_department(user, department):
	assert_can_assign()
	for label, doctype, value in (("Người dùng", "User", user), ("Khoa", DEPARTMENT, department)):
		if not value or not frappe.db.exists(doctype, value):
			frappe.throw(_("{0} {1} không tồn tại").format(_(label), value or ""))
	if department in get_user_departments(user):
		return False
	frappe.get_doc(
		{
			"doctype": "User Permission",
			"user": user,
			"allow": DEPARTMENT,
			"for_value": department,
			"apply_to_all_doctypes": 0,
			"applicable_for": UP_APPLICABLE_FOR,
		}
	).insert(ignore_permissions=True)
	return True


def unassign_department(user, department):
	assert_can_assign()
	names = frappe.get_all(
		"User Permission", {"user": user, "allow": DEPARTMENT, "for_value": department}, pluck="name"
	)
	for name in names:
		frappe.delete_doc("User Permission", name, ignore_permissions=True)
	return bool(names)


def readable_departments(doctype, user=None, ptype="read"):
	"""Tập khoa người dùng đọc được trên DocType; None nếu quyền đọc không bị hẹp theo khoa (FEAT-005).
	`ptype` khác "read": tập khoa của quyền đó, vd "create", "write"."""
	user = user or frappe.session.user
	if doctype not in SCOPE_RULES or not _is_scoped(doctype, ptype, user):
		return None
	return get_user_departments(user)


def nc_doctypes():
	"""Mọi DocType cha tên `NC ` (đọc CSDL, không liệt kê cứng: tự gồm DocType FEAT sau thêm)."""
	return frappe.get_all("DocType", {"name": ["like", "NC %"], "istable": 0}, pluck="name", order_by="name")


def read_only_violations(role=readonly.READ_ONLY_ROLE):
	"""Quét quyền hiệu lực (DocPerm, Custom DocPerm, Workflow) của `role`; rỗng = chỉ đọc (FR-ACC-007).

	Vận hành: `bench --site <site> execute normcore.core.permissions.read_only_violations`.
	"""
	doctypes = nc_doctypes()
	out = []
	for dt in doctypes:
		perms = [p.as_dict() for p in frappe.get_meta(dt).get("permissions") or []]
		out.extend(readonly.perm_violations(dt, perms, role))
	names = frappe.get_all("Workflow", {"document_type": ["in", doctypes]}, pluck="name") if doctypes else []
	workflows = []
	for name in names:
		wf = frappe.get_doc("Workflow", name)
		workflows.append(
			{
				"name": wf.name,
				"document_type": wf.document_type,
				"transitions": [
					{"state": t.state, "action": t.action, "allowed": t.allowed} for t in wf.transitions
				],
				"states": [{"state": s.state, "allow_edit": s.allow_edit} for s in wf.states],
			}
		)
	out.extend(readonly.workflow_violations(workflows, role))
	return out
