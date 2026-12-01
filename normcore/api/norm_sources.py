"""NORM-94 YC-01: nguồn khởi tạo bộ định mức cho nút trên form dịch vụ.
Tách khỏi api/norm.py vì AMD-025-02 giữ api/norm.py không đổi (test FEAT-025/038 so với origin/develop)."""

import frappe

NS = "NC Norm Set"


def _can_create_for(department):
	return frappe.has_permission(NS, "create", doc=frappe.get_doc({"doctype": NS, "department": department}))


@frappe.whitelist()
def service_norm_sources(service):
	"""Quy trình đã ban hành của dịch vụ mà người gọi đọc được, làm nguồn khởi tạo bộ định mức (NORM-94 YC-01).
	Không có quyền tạo NC Norm Set thì trả rỗng; máy chủ vẫn kiểm quyền trong create_norm_set."""
	if not frappe.has_permission(NS, "create"):
		return []
	procs = frappe.get_list(
		"NC Clinical Procedure",
		filters={"technical_service": service, "workflow_state": "Đã ban hành"},
		fields=["name", "department", "version_no", "effective_date"],
		order_by="department asc, version_no desc",
	)
	# phạm vi khoa: chỉ khoa mà người gọi được tạo bộ định mức (cùng kiểm với create_norm_set)
	procs = [p for p in procs if _can_create_for(p.department)]
	names = {
		d.name: d.department_name
		for d in frappe.get_all(
			"NC Department",
			{"name": ["in", [p.department for p in procs] or [""]]},
			["name", "department_name"],
		)
	}
	return [
		{
			"procedure": p.name,
			"department": p.department,
			"department_name": names.get(p.department) or p.department,
			"version_no": p.version_no,
			"effective_date": p.effective_date,
		}
		for p in procs
	]
