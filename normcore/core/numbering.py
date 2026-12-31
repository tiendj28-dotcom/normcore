"""Bộ đếm mã riêng cho từng loại bản ghi (NORM-117 YC-30).

Mã khai kiểu "format:HSTT-{YYYY}-{####}" thì Frappe đếm mọi loại trên cùng một bộ đếm trống tên, nên số của loại này
nhảy theo loại khác. Ở đây phần {####} lấy từ bộ đếm mang tên DocType; mẫu mã vẫn khai ở `autoname` của DocType.
hooks.py nhập tệp này, nên `frappe` chỉ nhập bên trong hàm (test đơn vị đọc hooks không có Frappe).
"""

import re

DOCTYPES = (
	"NC Adjustment Suggestion",
	"NC Benchmark Price",
	"NC CPI Index",
	"NC Equipment Compliance",
	"NC Item Price",
	"NC Price Proposal",
	"NC Procedure Change Request",
	"NC Time Study",
)
_PARAM = re.compile(r"\{([^{}]+)\}")
_NUMBER = re.compile(r"(\d+)$")


def series_key(doctype) -> str:
	return f"normcore:{doctype}"


def set_name(doc, method=None):
	"""Hook `autoname` của các loại trong DOCTYPES (hooks.py)."""
	import frappe
	from frappe.model.naming import getseries, parse_naming_series

	def value(match):
		param = match.group(1)
		if set(param) == {"#"}:
			return getseries(series_key(doc.doctype), len(param))
		return parse_naming_series([param], doc=doc)

	pattern = frappe.get_meta(doc.doctype).autoname.split(":", 1)[1]
	doc.name = _PARAM.sub(value, pattern)


def largest_number(names) -> int:
	"""Số đứng cuối lớn nhất trong danh sách mã; mã không kết thúc bằng số thì bỏ qua."""
	return max((int(m.group(1)) for n in names if (m := _NUMBER.search(n or ""))), default=0)


def start_series(doctype):
	"""Đặt bộ đếm của một loại bằng số lớn nhất đang có; không bao giờ lùi số."""
	import frappe

	largest = largest_number(frappe.get_all(doctype, pluck="name"))
	frappe.db.sql(
		"""insert into `tabSeries` (`name`, `current`) values (%s, %s)
		on duplicate key update `current` = greatest(`current`, values(`current`))""",
		(series_key(doctype), largest),
	)
