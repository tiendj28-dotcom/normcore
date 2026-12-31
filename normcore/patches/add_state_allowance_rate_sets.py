from normcore.nc_costing.doctype.nc_allowance_rate_set.nc_allowance_rate_set import ensure_state_rate_sets


def execute():
	"""FEAT-040 (FR-RES-027): nạp hai bộ mức phụ cấp nhà nước cho site đã có; chạy lại không trùng."""
	ensure_state_rate_sets()
