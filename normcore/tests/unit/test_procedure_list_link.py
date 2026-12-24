"""AMD-QTKT-UI-01: bấm một quy trình trong danh sách mở trình soạn, và từ trình soạn vẫn vào được form gốc."""

from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
LIST = ROOT / "nc_procedure" / "doctype" / "nc_clinical_procedure" / "nc_clinical_procedure_list.js"
VUE = ROOT / "public" / "js" / "procedure_editor" / "ProcedureEditor.vue"


def test_danh_sach_mo_trinh_soan():
	js = LIST.read_text(encoding="utf-8")
	assert 'get_form_link: (doc) => frappe.router.make_url(["procedure-editor", doc.name])' in js


def test_trinh_soan_van_mo_duoc_form_goc():
	assert 'frappe.set_route("Form", "NC Clinical Procedure", this.doc.name)' in VUE.read_text(
		encoding="utf-8"
	)
