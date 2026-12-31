from normcore.nc_costing.doctype.nc_allowance_rate_set.nc_allowance_rate_set import link_legal_documents


def execute():
	"""NORM-117 YC-14: nối bộ mức phụ cấp với văn bản cùng số trong thư viện; chạy lại không đổi liên kết đã có."""
	link_legal_documents()
