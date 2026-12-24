import { createApp } from "vue";
import ProcedureEditor from "./ProcedureEditor.vue";
import ProcedureCompare from "./ProcedureCompare.vue";
import StepForm from "./StepForm.vue";
import ReviewThread from "./ReviewThread.vue";

frappe.provide("normcore");

// Gắn ứng dụng Vue vào trang Desk. Trình duyệt chỉ gọi API whitelisted, không ghi thẳng DocType (ADR-010).
// Bản 1.2 (AMD-UX12-01): khung trang (tiêu đề = tên dịch vụ, thanh chuỗi 4 bước, khối "Việc tiếp theo") nằm ở đây,
// ngoài thành phần Vue; chỉ đọc normcore.api.service.get_chain_status và tên dịch vụ.
normcore.ProcedureEditor = class {
	constructor(page, name) {
		this.page = page;
		this.chain = $('<div class="nc-norm-grid-chain"></div>').appendTo(page.main);
		const mount = $('<div class="nc-procedure-editor"></div>').appendTo(page.main);
		this.app = createApp(ProcedureEditor, { initialName: name || "", onLoaded: (state) => this.show_frame(state) });
		this.app.component("ProcedureCompare", ProcedureCompare); // đăng ký toàn cục: ProcedureEditor.vue không import (harness Node chạy khối script)
		this.app.component("StepForm", StepForm);
		this.app.component("ReviewThread", ReviewThread);
		SetVueGlobals(this.app); // cung cấp __() cho template, như các ứng dụng Vue của Frappe
		this.vm = this.app.mount(mount[0]);
	}
	show(name, target) {
		return this.vm.show(name, target);
	}
	load(name) {
		this.vm.load(name);
	}
	show_frame(state) {
		const doc = state.doc;
		const service = doc.technical_service;
		this.state = state;
		this.page.set_secondary_action(__("Back to service"), () => frappe.set_route("Form", "NC Technical Service", service));
		if (frappe.model.can_read("NC Technical Service")) {
			frappe.db.get_value("NC Technical Service", service, "service_name").then((r) => {
				if (this.state !== state) return;
				const label = (r.message && r.message.service_name) || service;
				this.page.set_title(label);
				this.vm.names = { ...this.vm.names, service: label };
			});
		} else this.page.set_title(service);
		if (doc.department && frappe.model.can_read("NC Department")) {
			frappe.db.get_value("NC Department", doc.department, "department_name").then((r) => {
				if (this.state === state && r.message) this.vm.names = { ...this.vm.names, department: r.message.department_name };
			});
		}
		if (!normcore.chain) return;
		frappe.call({
			method: "normcore.api.service.get_chain_status",
			args: { service },
			callback: (r) => {
				if (!r.message || this.state !== state) return;
				this.render_frame(state, normcore.chain.steps(r.message.items));
			},
			error: () => this.chain.empty(), // thanh chuỗi chỉ là chỉ dẫn; lỗi thì trình soạn vẫn dùng được
		});
	}
	render_frame(state, steps) {
		const doc = state.doc;
		const norm = steps.find((s) => s.key === "norm_set");
		let what, label, hint, go;
		// Khi đang soạn hoặc đang duyệt, việc cần làm đã nằm trong ProcedureEditor.vue (AMD-QTKT-UI-01)
		if (doc.workflow_state === "Đã ban hành" && norm && norm.state === "done") {
			what = __("This service already has a locked norm set");
			label = __("Open norm grid");
			go = () => frappe.set_route("norm-grid", norm.rows[0].name);
		} else if (doc.workflow_state === "Đã ban hành") {
			what = __("Create the norm set from the published procedure");
			if (frappe.model.can_create("NC Norm Set")) {
				label = __("Create norm set");
				go = () => frappe.require("/assets/normcore/js/norm_create.js", () => normcore.norm.create(doc.name));
			} else hint = __("The performing department does this step.");
		}
		this.chain.html(
			normcore.chain.bar_html(steps, { here: "procedure", compact: true }) + (what ? normcore.chain.next_html(what, label, hint) : "")
		);
		if (go) this.chain.find(".nc-next__btn").on("click", go);
	}
};
