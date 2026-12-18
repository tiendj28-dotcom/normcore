"""Danh mục kỹ thuật theo Quyết định 2538/QĐ-BYT (AMD-SVC2538-01, FR-SVC-012..014). Python thuần.

Phụ lục 1: 30 chương (= chuyên khoa). Phụ lục 2: 9.943 kỹ thuật, khóa `<số chương>.<STT của chương>`.
Dữ liệu nằm ở `data/qd2538_danh_muc_ky_thuat.csv` (bản sao của `docs/data/qd2538-danh-muc-ky-thuat.csv`).
"""

import csv
import re
from pathlib import Path

DATA_FILE = Path(__file__).resolve().parent / "data" / "qd2538_danh_muc_ky_thuat.csv"
EXPECTED_ROWS = 9943

# Phụ lục 1: (số chương, tên chương)
CHAPTERS = (
	(1, "Thần kinh"),
	(2, "Tuần hoàn"),
	(3, "Hô hấp"),
	(4, "Tiêu hóa"),
	(5, "Tiết niệu"),
	(6, "Nội tiết"),
	(7, "Tạo máu và lympho"),
	(8, "Cơ xương khớp (CXK)"),
	(9, "Mắt"),
	(10, "Tai"),
	(11, "Mũi họng miệng (TMH)"),
	(12, "Sinh dục nam"),
	(13, "Sinh dục nữ"),
	(14, "Sản khoa - Sơ sinh"),
	(15, "Da và lớp bao phủ"),
	(16, "Tạo hình - Thẩm mỹ (THTM)"),
	(17, "YHHN - Hóa trị - Xạ trị (YHHN)"),
	(18, "YHCT"),
	(19, "PHCN"),
	(20, "Tâm thần"),
	(21, "GMHS"),
	(22, "Kỹ thuật chung (KT chung)"),
	(23, "Điện quang"),
	(24, "Hóa sinh"),
	(25, "Huyết học"),
	(26, "Dị ứng - MDLS"),
	(27, "Di truyền - Sinh học phân tử (DT-SHPT)"),
	(28, "Vi sinh"),
	(29, "Giải phẫu bệnh (GPB)"),
	(30, "Dinh dưỡng lâm sàng (DDLS)"),
)

PTTT_CLASSES = ("P1", "P2", "P3", "PD", "T1", "T2", "T3", "TD")

_CODE = re.compile(r"^\d{1,2}\.\d{1,4}$")


def chapter_code(no) -> str:
	"""Mã NC Specialty của một chương: số chương dạng chuỗi ("1" đến "30")."""
	return str(int(no))


def catalog_code(chapter_no, chapter_stt) -> str:
	return f"{int(chapter_no)}.{int(chapter_stt)}"


def looks_like_catalog_code(code) -> bool:
	"""Mã có dạng `<số chương>.<STT>` của danh mục (vd `1.1`, `30.36`)."""
	return bool(_CODE.match(str(code or "").strip()))


def read_rows(path=None) -> list:
	"""Đọc tệp danh mục thành danh sách dict theo fieldname của NC Technique Catalog."""
	rows = []
	with open(path or DATA_FILE, encoding="utf-8-sig", newline="") as fh:
		for r in csv.DictReader(fh):
			pttt = (r["pttt_class"] or "").strip()
			if pttt and pttt not in PTTT_CLASSES:
				raise ValueError(f"Phân loại PTTT lạ '{pttt}' ở mã {r['catalog_code']}")
			rows.append(
				{
					"catalog_code": catalog_code(r["chapter_no"], r["chapter_stt"]),
					"chapter": chapter_code(r["chapter_no"]),
					"chapter_stt": int(r["chapter_stt"]),
					"moh_stt": int(r["moh_stt"]),
					"technique_name": r["technique_name"].strip(),
					"legacy_codes": (r["legacy_codes"] or "").strip(),
					"pttt_class": pttt,
				}
			)
	return rows
