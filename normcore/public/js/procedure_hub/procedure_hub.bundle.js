import { createApp } from "vue";
import ProcedureHub from "./ProcedureHub.vue";

frappe.provide("normcore");

// Gắn ứng dụng Vue vào trang Desk; chỉ gọi API đọc normcore.api.procedure_hub (AMD-QTKT-UI-02).
normcore.ProcedureHub = class {
	constructor(page) {
		const mount = $('<div class="nc-procedure-hub"></div>').appendTo(page.main);
		this.app = createApp(ProcedureHub);
		SetVueGlobals(this.app);
		this.vm = this.app.mount(mount[0]);
	}
	show(view) {
		this.vm.show(view === "tasks" ? "tasks" : "list");
	}
};
