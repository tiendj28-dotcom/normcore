"""NORM-102: mỗi lần tính chỉ giữ một bản ghi hồ sơ nén (mới nhất). Chạy lại không đổi gì thêm."""

import frappe

from normcore.api.export import RUN, _bundle_records


def execute():
	runs = frappe.get_all(
		"File",
		filters={
			"attached_to_doctype": RUN,
			"is_folder": 0,
			"file_name": ["like", "ho-so-%.zip"],
		},
		pluck="attached_to_name",
		distinct=True,
	)
	for run in runs:
		for rec in _bundle_records(run)[1:]:
			frappe.delete_doc("File", rec.name, ignore_permissions=True, force=True)
