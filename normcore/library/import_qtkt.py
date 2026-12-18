"""Nạp sẵn văn bản Hướng dẫn QTKT của Bộ Y tế vào thư viện (AMD-QTKT-01).

PDF và bảng kê nằm trong app (procedure/data/qtkt/) nên đi theo mã nguồn khi triển khai. Chạy một lần sau khi
cài hoặc cập nhật app:

    bench --site <site> execute normcore.library.import_qtkt.run

PDF lưu bằng Git LFS: máy chủ phải cài git-lfs (`git lfs install`, `git lfs pull`) trước khi chạy.
Văn bản đã có (trùng số hiệu) thì bỏ qua, nên chạy lại không tạo trùng. Lập chỉ mục chạy nền như khi tải lên tay.
"""

import json
import os

DT = "NC Legal Document"
FOLDER = os.path.join(os.path.dirname(os.path.dirname(__file__)), "procedure", "data", "qtkt")
ISSUER = "Bộ Y tế"
DOC_TYPE = "Quyết định"
LFS_POINTER = b"version https://git-lfs.github.com/spec/"


def read_manifest(folder=FOLDER):
	with open(os.path.join(folder, "manifest.json"), encoding="utf-8") as fh:
		return json.load(fh)["documents"]


def is_lfs_pointer(path):
	"""True nếu tệp là con trỏ Git LFS (máy chủ chưa cài git-lfs nên chưa tải PDF thật)."""
	with open(path, "rb") as fh:
		return fh.read(len(LFS_POINTER)) == LFS_POINTER


def run(folder=FOLDER):
	"""Tạo văn bản cho từng mục của bảng kê chưa có trong thư viện; in kết quả từng tập."""
	import frappe  # chỉ cần trên site; bảng kê và kiểm con trỏ LFS là hàm thuần (unit test không có frappe)

	previous = frappe.session.user
	frappe.set_user("Administrator")
	created = []
	try:
		for item in read_manifest(folder):
			name = frappe.db.get_value(DT, {"doc_number": item["doc_number"]})
			if name:
				print(f"bỏ qua {item['doc_number']}: đã có {name}")
				continue
			path = os.path.join(folder, item["file"])
			if not os.path.exists(path):
				print(f"thiếu tệp {item['file']}")
				continue
			if is_lfs_pointer(path):
				print(
					f"{item['file']} chỉ là con trỏ Git LFS: cài git-lfs rồi chạy `git lfs pull` trong apps/normcore"
				)
				continue
			created.append(_create(item, path))
			frappe.db.commit()
			print(f"tạo {created[-1]} - {item['doc_number']} {item['title']}")
	finally:
		frappe.set_user(previous)
	return created


def _create(item, path):
	import frappe

	doc = frappe.get_doc(
		{
			"doctype": DT,
			"doc_number": item["doc_number"],
			"title": item["title"],
			"doc_type": DOC_TYPE,
			"issuer": ISSUER,
			"issue_date": item["issue_date"],
			"effective_date": item["effective_date"],
			"is_procedure_guideline": 1,
		}
	)
	with open(path, "rb") as fh:
		content = fh.read()
	f = frappe.get_doc(
		{"doctype": "File", "file_name": item["file"], "content": content, "is_private": 1}
	).insert(ignore_permissions=True)
	doc.file = f.file_url
	doc.insert()
	f.db_set({"attached_to_doctype": DT, "attached_to_name": doc.name, "attached_to_field": "file"})
	if item.get("date_note"):
		doc.add_comment("Comment", item["date_note"])
	return doc.name
