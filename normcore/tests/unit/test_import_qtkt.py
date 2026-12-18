"""Bảng kê văn bản QTKT nạp sẵn (AMD-QTKT-01): mỗi mục có tệp, số hiệu khớp danh mục QĐ của Bộ."""

import os

from normcore.library.import_qtkt import FOLDER, is_lfs_pointer, read_manifest
from normcore.procedure.moh_guidelines import read_rows


def test_bang_ke_qtkt_co_tep_va_khop_danh_muc():
	items = read_manifest()
	numbers = [i["doc_number"] for i in items]
	assert len(numbers) == len(set(numbers))
	catalog = {r["so_qd"] for r in read_rows()}
	for item in items:
		assert os.path.getsize(os.path.join(FOLDER, item["file"])) > 0, item["file"]
		assert item["doc_number"] in catalog, item["doc_number"]
		assert item["issue_date"] <= item["effective_date"]


def test_nhan_ra_con_tro_git_lfs(tmp_path):
	p = tmp_path / "a.pdf"
	p.write_bytes(b"version https://git-lfs.github.com/spec/v1\noid sha256:abc\nsize 10\n")
	assert is_lfs_pointer(p)
	p.write_bytes(b"%PDF-1.7")
	assert not is_lfs_pointer(p)
