// AMD-QTKT-UI-02: "Việc của tôi" (/procedure-hub/tasks) và "Danh sách quy trình" (/procedure-hub).
frappe.pages["procedure-hub"].on_page_load = function (wrapper) {
	const page = frappe.ui.make_app_page({ parent: wrapper, title: __("Technical procedures"), single_column: true });
	frappe.require("procedure_hub.bundle.js").then(() => {
		wrapper.procedure_hub = new normcore.ProcedureHub(page);
		wrapper.procedure_hub.show(frappe.get_route()[1]);
	});
};

frappe.pages["procedure-hub"].on_page_show = function (wrapper) {
	if (wrapper.procedure_hub) wrapper.procedure_hub.show(frappe.get_route()[1]);
};
