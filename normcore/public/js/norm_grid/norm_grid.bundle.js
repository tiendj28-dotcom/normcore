import { createApp } from "vue";
import NormGrid from "./NormGrid.vue";

frappe.provide("normcore");

// Gắn ứng dụng Vue vào trang Desk. Trình duyệt chỉ gọi API whitelisted normcore.api.norm.*, không ghi thẳng DocType (ADR-010).
// Bản 1.2 (AMD-UX12-01): phần khung trang (tiêu đề = tên dịch vụ, thanh chuỗi 4 bước, khối "Việc tiếp theo") nằm ở
// đây, ngoài thành phần Vue; chỉ đọc normcore.api.service.get_chain_status.
normcore.NormGrid = class {
	constructor(page, name) {
		this.page = page;
		this.chain = $('<div class="nc-norm-grid-chain"></div>').appendTo(page.main);
		const mount = $('<div class="nc-norm-grid"></div>').appendTo(page.main);
		this.app = createApp(NormGrid, { initialName: name || "", onLoaded: (doc) => this.show_frame(doc) });
		SetVueGlobals(this.app);
		this.vm = this.app.mount(mount[0]);
	}
	load(name) {
		this.vm.load(name);
	}
	show_frame(doc) {
		const service = doc.technical_service;
		this.page.set_title(doc.technical_service_name || service);
		this.page.clear_secondary_action && this.page.clear_secondary_action();
		this.page.set_secondary_action(__("Back to service"), () => frappe.set_route("Form", "NC Technical Service", service));
		if (!normcore.chain) return;
		this.doc = doc;
		frappe.call({
			method: "normcore.api.service.get_chain_status",
			args: { service },
			callback: (r) => {
				if (!r.message || this.doc !== doc) return;
				this.render_frame(doc, normcore.chain.steps(r.message.items));
			},
			error: () => this.chain.empty(), // thanh chuỗi chỉ là chỉ dẫn; lỗi thì lưới vẫn dùng được
		});
	}
	render_frame(doc, steps) {
		const cost = steps.find((s) => s.key === "cost");
		let what, label, hint, go;
		if (doc.status === "Nháp") {
			what = __("Review each line, then confirm professionally");
			hint = __("A locked norm set is required before costing.");
		} else if (doc.status === "Đã xác nhận chuyên môn") {
			what = __("Waiting for Finance to lock this norm set");
		} else if (doc.status === "Đã khóa" && cost && cost.state === "done") {
			what = __("This service has been costed");
			label = __("View cost breakdown");
			go = () => frappe.set_route(cost.rows[0].route.replace(/^\/app\//, ""));
		} else if (doc.status === "Đã khóa") {
			what = __("Calculate the cost of this service");
			if (frappe.model.can_read("NC Costing Run")) {
				label = __("Open costing runs");
				go = () => frappe.set_route("List", "NC Costing Run");
			} else hint = __("Finance does this step.");
		}
		this.chain.html(
			normcore.chain.bar_html(steps, { here: "norm_set", compact: true }) + (what ? normcore.chain.next_html(what, label, hint) : "")
		);
		if (go) this.chain.find(".nc-next__btn").on("click", go);
	}
};
