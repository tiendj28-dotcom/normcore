from frappe.model.document import Document

from normcore.nc_costing.doctype.nc_norm_set.nc_norm_set import guard_line_row


class NCNormLine(Document):
	def validate(self):
		guard_line_row(self)  # NORM-94 YC-03
