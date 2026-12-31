from normcore.core import numbering


def execute():
	"""NORM-117 YC-30: mỗi loại bản ghi đếm tiếp từ số lớn nhất đang có; mã cũ giữ nguyên."""
	for doctype in numbering.DOCTYPES:
		numbering.start_series(doctype)
