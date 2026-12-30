"""Khởi động bề mặt /nc (NORM-114, AMD-NORM114-01). Chỉ đọc: người dùng, vai trò, các vai được mở."""

import frappe
from frappe import _

from normcore.core import permissions as scope
from normcore.core.nc_personas import PERSONAS, desk_base, is_read_only, persona_cards, personas_for

PROCEDURE = "NC Clinical Procedure"


@frappe.whitelist()
def get_boot():
	user = frappe.session.user
	if user == "Guest":
		frappe.throw(_("Bạn cần đăng nhập"), frappe.PermissionError)
	roles = [r for r in frappe.get_roles(user) if r.startswith("NC ")]
	is_admin = user == "Administrator" or "System Manager" in frappe.get_roles(user)
	personas = personas_for(roles, is_admin)
	departments = scope.readable_departments(PROCEDURE) or []
	return {
		"user": user,
		"full_name": frappe.utils.get_fullname(user),
		"roles": roles,
		"personas": [
			{k: p[k] for k in ("key", "label", "home", "nav", "subnav") if k in p} for p in personas
		],
		"persona_cards": persona_cards(personas),
		"desk_base": desk_base(int(frappe.__version__.split(".")[0]), frappe.conf.get("nc_desk_base")),
		"departments": sorted(departments),
		"read_only": is_read_only(roles) and not is_admin,
		"is_admin": is_admin,
	}
