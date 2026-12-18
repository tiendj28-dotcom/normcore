"""Danh mục các quyết định "Hướng dẫn quy trình kỹ thuật" của Bộ Y tế (REF-12, AMD-QTKT-01). Hàm thuần.

Dữ liệu: `data/qtkt_byt_danh_muc.csv`, bản sao của `docs/data/qtkt-byt-danh-muc.csv`.
Dùng để nhắc các tập QTKT của chương dịch vụ chưa nạp vào thư viện (FR-AI-021).
"""

import csv
import os
from functools import lru_cache

DATA_FILE = os.path.join(os.path.dirname(__file__), "data", "qtkt_byt_danh_muc.csv")
NEW_SERIES = "moi"
# Quyết định đính chính, sửa đổi hiệu lực: không phải tập QTKT để nạp
_NOT_VOLUME = ("Đính chính", "Sửa đổi", "Bãi bỏ")


@lru_cache(maxsize=1)
def read_rows():
	with open(DATA_FILE, encoding="utf-8-sig", newline="") as fh:
		return tuple(dict(r) for r in csv.DictReader(fh))


def volumes_for_chapter(chapter):
	"""Các tập QTKT ứng với chương QĐ 2538: ưu tiên loạt mới; chương chưa có loạt mới thì trả các QĐ cũ, lẻ.

	Mỗi phần tử: {so_qd, ngay_ban_hanh, ten_tai_lieu, hieu_luc_tu, loat}.
	"""
	chapter = str(chapter or "").strip()
	if not chapter:
		return []
	rows = [
		r
		for r in read_rows()
		if r["chuong_qd2538"] == chapter and not r["ten_tai_lieu"].startswith(_NOT_VOLUME)
	]
	new = [r for r in rows if r["loat"] == NEW_SERIES]
	keep = ("so_qd", "ngay_ban_hanh", "ten_tai_lieu", "hieu_luc_tu", "loat")
	return [{k: r[k] for k in keep} for r in (new or rows)]
