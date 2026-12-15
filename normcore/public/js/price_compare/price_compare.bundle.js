import { createApp } from "vue";
import PriceCompare from "./PriceCompare.vue";

frappe.provide("normcore");

// Gắn ứng dụng Vue vào trang Desk. Trình duyệt chỉ gọi normcore.api.price_compare (FEAT-028).
// Bản 1.2 (AMD-UX12-01): khung trang (tiêu đề = tên lần tính giá, lối về lần tính, khối "Việc tiếp theo") nằm ở đây.
normcore.PriceCompare = class {
	constructor(page, run) {
		this.page = page;
		this.frame = $('<div class="nc-norm-grid-chain"></div>').appendTo(page.main);
		const mount = $('<div class="nc-pc"></div>').appendTo(page.main);
		this.app = createApp(PriceCompare, { initialRun: run || "", onLoaded: (r) => this.show_frame(r) });
		SetVueGlobals(this.app);
		this.vm = this.app.mount(mount[0]);
	}
	load(run) {
		this.vm.load(run);
	}
	show_frame(run) {
		this.page.set_title(run.title || run.name || __("Price comparison"));
		if (run.name && frappe.model.can_read("NC Costing Run")) {
			this.page.set_secondary_action(__("Back to costing run"), () => frappe.set_route("Form", "NC Costing Run", run.name));
		}
		if (!normcore.chain || !frappe.model.can_read("NC Price Proposal")) return this.frame.empty();
		const locked = run.status === "Đã khóa" || !!run.based_on_run;
		this.frame.html(
			normcore.chain.next_html(
				__("When the comparison is done, prepare a price proposal for approval"),
				__("Open price proposals"),
				locked ? "" : __("The costing run must be locked before a price proposal can be created.")
			)
		);
		this.frame.find(".nc-next__btn").on("click", () => frappe.set_route("List", "NC Price Proposal"));
	}
};
