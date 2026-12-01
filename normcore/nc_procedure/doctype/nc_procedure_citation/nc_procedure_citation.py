from frappe.model.document import Document

from normcore.nc_procedure.doctype.nc_clinical_procedure.nc_clinical_procedure import guard_child_row


class NCProcedureCitation(Document):
	def validate(self):
		guard_child_row(self)  # NORM-94 YC-03
