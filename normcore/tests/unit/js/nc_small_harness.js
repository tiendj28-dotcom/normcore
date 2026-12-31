// Hành vi của các màn /nc sửa ở NORM-115 T71: chạy mã thật trong Node, in một dòng JSON.
const { load, vue, flush, mount } = require("./nc_app_loader.js");

const scenario = process.argv[2];
const handlers = {};
global.window = {
	addEventListener: (n, f) => (handlers[n] ||= []).push(f),
	removeEventListener() {},
	nc_boot: { boot: { is_admin: false, personas: ["bs", "dd", "tk", "hd", "gd", "tc", "ks", "qt"].map((key) => ({ key, screens: [] })), roles: [], departments: [] } },
};
global.document = { addEventListener() {}, removeEventListener() {}, hidden: false, querySelector: () => null, getElementById: () => null };
global.location = { hash: "" };
global.history = { replaceState() {} };
global.setInterval = () => 1;
global.clearInterval = () => {};
const wait = (ms = 20) => new Promise((ok) => setTimeout(ok, ms));
const i18n = { __: (s, a) => String(s).replace(/\{(\d+)\}/g, (_, i) => (a ? a[i] : "")) };
const names = { nameMap: async () => ({}), withNames: async (r) => r, withTaskNames: async (r) => r || [] };
const loadJs = (over = {}) => {
	const useLoad = (fn) => {
		const data = vue.ref(null);
		const go = async () => (data.value = await fn());
		go();
		return { state: vue.ref("ok"), data, error: vue.ref(""), reload: go, refresh: go };
	};
	return { useLoad, toast() {}, toastNext() {}, useCanCreate: () => vue.ref(false), useWork: () => ({ busy: vue.ref(false), note: vue.ref(""), work: (f) => f() }), guardLeave() {}, ...over };
};

const run = {
	// N6: mỗi loại bản ghi mở đúng màn của nó
	search() {
		window.nc_boot.boot.personas = [
			{ key: "bs", screens: [["bs.soan", ""], ["bs.dm", ""]] },
			{ key: "tc", screens: [["tc.tg.kq", ""], ["tc.gia.pa", ""]] },
		];
		const r = load("routes.js", { "i18n.js": i18n });
		return { norm: r.screenOf("NC Norm Set", "DM-1", "Nháp"), run: r.screenOf("NC Costing Run", "LT-1", "Nháp"), procedure: r.screenOf("NC Clinical Procedure", "QT-1", "Nháp"), price: r.screenOf("NC Price Proposal", "PA-1", "Nháp"), persona: r.personaOf("Chờ ban hành") };
	},
	// N12: dòng nhân công có sẵn "phút"; thiếu gì nêu hết một lần
	async norm_line() {
		const v = load("components/NormLineForm.vue", { "i18n.js": i18n, "api.js": { call: async () => ({}), getList: async () => [] }, "names.js": load("names.js", { "i18n.js": i18n, "api.js": {} }), "load.js": loadJs() }).default;
		const f = v.setup({ cap: 10, steps: [], line: null, group: { step_id: "S1" }, options: { basis: ["Ước tính"] }, paraclinical: false, hasSystem: false, templateItems: [] }, { emit() {} });
		const uom = f.f.uom;
		f.f.component = "SUPPLY";
		f.onComponent();
		f.f.basis = "";
		const cleared = f.f.uom;
		const missing = f.missing.value;
		f.f.component = "LABOR";
		f.onComponent();
		return { uom, cleared, missing, again: f.f.uom };
	},
	// N8: đồng hồ đang chạy thì hỏi trước khi sang bước khác
	async clock() {
		const saved = [];
		const steps = [{ step_id: "S1", step_title: "Một", job_titles: [], job_title_options: [], lines: [] }, { step_id: "S2", step_title: "Hai", job_titles: [], job_title_options: [], lines: [] }];
		const api = { call: async () => ({ steps, doc: { name: "P1" }, can_write: true, all_job_titles: [], lines: [] }), getList: async () => [], getDoc: async () => ({ lines: [] }), save: async (d) => (saved.push(JSON.parse(JSON.stringify(d.lines))), d) };
		const sheet = load("views/clinical/DdSheet.vue", { "i18n.js": i18n, "api.js": api, "names.js": names, "load.js": loadJs() }).default.setup({ arg: "P1", readOnly: false }, { emit() {} });
		mount();
		await wait();
		flush();
		const out = {};
		sheet.leaveTo(1);
		out.free = [sheet.at.value, !!sheet.going.value];
		sheet.leaveTo(0);
		const s = steps[0];
		sheet.toggle(s);
		sheet.leaveTo(1);
		out.held = [sheet.at.value, !!sheet.going.value];
		out.lack = sheet.lackOf(s);
		sheet.going.value = null; // "Ở lại": đồng hồ vẫn chạy
		out.running = !!sheet.row(s).run;
		sheet.row(s).job = "DD";
		sheet.row(s).sec = 90;
		sheet.leaveTo(1);
		await sheet.stopAndGo();
		out.after = [sheet.at.value, !!sheet.going.value, !!sheet.row(s).run];
		out.saved = saved;
		out.note = sheet.note.value;
		return out;
	},
	// bấm sang màn khác thì khung Thông báo đóng
	async bell() {
		const b = load("components/NcBell.vue", { "i18n.js": i18n, "names.js": names, "api.js": { call: async () => ({ unread: 0, assigned: [], pending: [], notifications: [] }) } }).default.setup();
		mount();
		await wait();
		b.open.value = true;
		handlers.hashchange.forEach((f) => f());
		return { open: b.open.value };
	},
	// NORM-116 YC-03: chuông mở màn theo trạng thái hiện tại của bản ghi
	async bell_state() {
		const P = "NC Clinical Procedure";
		const box = {
			unread: 2, pending: [],
			assigned: [{ name: "T1", reference_type: P, reference_name: "QT-1", state: "Chờ trưởng khoa duyệt" }],
			notifications: [{ name: "N1", document_type: P, document_name: "QT-1", state: "Chờ trưởng khoa duyệt" }, { name: "N2", document_type: P, document_name: "QT-2", state: "Nháp" }],
		};
		const b = load("components/NcBell.vue", { "i18n.js": i18n, "names.js": names, "api.js": { call: async () => box } }).default.setup();
		mount();
		await wait();
		return { waiting: b.box.notifications[0].href, returned: b.box.notifications[1].href, assigned: b.box.assigned[0].href };
	},
	// NORM-116 YC-05: một khoa thì điền sẵn; máy chủ từ chối khoa thì không treo dòng "Đang lấy nguồn…"
	async new_procedure() {
		const call = async (m) => {
			if (m.endsWith("get_departments")) return [{ name: "K1", department_name: "Khoa 1" }];
			if (m.endsWith("find_existing")) return {};
			throw new Error("Bạn không thuộc khoa này nên không tạo được quy trình cho khoa.");
		};
		const o = load("views/clinical/BsNew.vue", { "i18n.js": i18n, "api.js": { call, getList: async () => [] }, "load.js": loadJs() }).default.setup({ arg: "", readOnly: false }, { emit() {} });
		await wait();
		o.service.value = "DV1";
		flush();
		flush(); // khoa điền sẵn ở nhịp trước mới làm ô Khoa đổi
		await wait();
		return { department: o.department.value, err: o.err.value, aiMissing: o.aiMissing.value };
	},
	// NORM-116 YC-01: bấm vào dòng lỗi thì tới đúng phần, đúng bước
	place() {
		const { placeOf } = load("approval.js", { "i18n.js": i18n, "api.js": {}, "names.js": names, "load.js": loadJs() });
		const p = { steps: [{ step_id: "S001" }], resources: [], sections: [{ key: "monitoring", title: "Theo dõi", label: "Theo dõi" }] };
		return ["Phần Theo dõi còn trống, mới có tên các mục", 'Phần Theo dõi còn chỗ "[Cần điền]"', 'Bước S001 (A) còn chỗ "[Cần điền]"'].map((t) => placeOf(t, p));
	},
	// NORM-117 YC-41: không xem được giá thành thì chặng Giá nói "không có quyền xem", không nói "chưa có"
	chain_price() {
		const v = load("components/NcChain.vue", { "i18n.js": i18n }).default;
		const text = (cost, price) => v.setup({ dots: [{ key: "cost", state: cost }, { key: "price", state: price }], procedureState: "" }).steps.value[2].text;
		return { doctor: text("no_permission", "empty"), noRight: text("no_permission", "no_permission"), empty: text("empty", "empty"), costed: text("ok", "empty"), costedOnly: text("ok", "no_permission"), approved: text("ok", "ok") };
	},
	// NORM-117 YC-29: cảnh báo nội dung gọi tên phần theo mẫu đang dùng
	lab_titles() {
		const { checkOf } = load("approval.js", { "i18n.js": i18n, "api.js": {}, "names.js": names, "load.js": loadJs() });
		const none = (target_section) => ({ relation: "Chưa có căn cứ", target_section });
		const p = { steps: [], resources: [], relations: {}, sections: [{ key: "cautions", label: "Thận trọng", title: "An toàn", value: "x" }, { key: "overview", label: "Đại cương", title: "Đại cương", value: "x" }], citations: [none("Thận trọng"), none("Đại cương"), none("")] };
		return checkOf({ errors: [], warnings: { steps_without_resources: [], empty_sections: [] } }, p, null).warnings.map((w) => [w.text, w.place]);
	},
	// NORM-117 YC-26: lưu xong thì tự kiểm lại, hết lỗi là gửi được ngay
	async recheck() {
		const section = { key: "indications", label: "Chỉ định", title: "Chỉ định", value: "" };
		const doc = { name: "QT-1", can_edit: true, workflow_state: "Nháp", sections: [section], steps: [], citations: [], relations: {}, resources: [] };
		let checks = 0;
		const call = async (m, args) => {
			if (m.endsWith(".save_sections")) section.value = args.sections.indications;
			if (m.endsWith("get_submit_check")) return checks++, { errors: section.value ? [] : ["Phần Chỉ định còn trống"], warnings: { steps_without_resources: [], empty_sections: [] }, identity: { name: "QT-1" } };
			if (m.endsWith("get_review")) return { comments_by_step: {}, comments_by_section: {}, comments_general: [], open_comments: 0, actions: [], returns: [] };
			return JSON.parse(JSON.stringify(doc));
		};
		const e = load("views/clinical/BsDraft.vue", { "i18n.js": i18n, "names.js": names, "load.js": loadJs(), "api.js": { call, getList: async () => [] } }).default.setup({ arg: "QT-1", readOnly: false }, { emit() {} });
		mount();
		await wait();
		flush();
		await e.submit();
		const before = e.submitErrors.value.map((x) => x.text);
		e.draft.indications = "Đã điền";
		await e.saveText();
		return { before, after: e.submitErrors.value, checks, note: e.note.value };
	},
	// NORM-117 YC-33: dòng Giá thành dẫn về kết quả đang xem; YC-15: nút mở Tham số vận hành theo câu báo và quyền
	async explain_own() {
		const header = { service: "DV", department: "K1", price_category: "", run_status: "Đã khóa", costing_date: "2026-08-01" };
		const other = { key: "cost", rows: [{ department: "K1", doctype: "NC Service Cost", name: "SC-9", status: "Đã tính" }] };
		const norm = { key: "norm_set", rows: [{ department: "K1", name: "DM-1" }, { department: "K2", name: "DM-2" }] };
		const call = async (m) => (m.endsWith("get_explanation") ? { header } : { items: [other, norm] });
		const o = load("views/finance/TcExplain.vue", { "i18n.js": i18n, "names.js": names, "load.js": loadJs(), "api.js": { call, getList: async () => [] } }).default.setup({ arg: "SC-1", screen: "tc.tg.gt" });
		await wait();
		return { cost: o.own(other), norm: o.own(norm).map((r) => r.name) };
	},
	// NORM-117 YC-15: báo thiếu cấu hình thì có nút mở, chỉ với người vào được Tham số vận hành
	run_settings() {
		let allowed = true;
		const o = load("views/finance/TcRuns.vue", { "i18n.js": i18n, "names.js": names, "load.js": loadJs(), "routes.js": { canOpen: (s) => allowed && s === "qt.ts" }, "api.js": { call: async () => ({}), getList: async () => [], setValue: async () => ({}) } }).default.setup({ arg: "", readOnly: false });
		const ask = (may) => {
			allowed = may;
			return ["Chưa chạy được: khai Nhóm tự chủ tài chính ở Tham số vận hành, mục Phân loại đơn vị", "Lỗi khác", ""].map(o.needsSettings);
		};
		return { admin: ask(true), finance: ask(false) };
	},
	// hàng chờ hội đồng: chỉ người có nút mới thấy "chờ bạn quyết định"
	async council() {
		let now = [];
		const call = async () => ({ items: [{ name: "QT-1", service_name: "A", actions: now }], secretary: null });
		const title = async (actions) => {
			now = actions;
			const v = load("views/clinical/TkApprove.vue", { "i18n.js": i18n, "api.js": { call }, "load.js": loadJs(), "approval.js": { identityOf: (c) => c, useApproval: () => ({}) } }).default;
			const o = v.setup({ council: true, readOnly: false, approveAction: "Thông qua", titleText: "Hội đồng" });
			await wait();
			return o.title.value;
		};
		return { member: await title([]), secretary: await title(["Thông qua", "Từ chối"]) };
	},
	// N18: hộp Ban hành mang theo kết luận của hội đồng
	async publish() {
		const rv = { deviations: [], open_comments: 0, decision_no: "", effective_date: "", council_conclusion: { by: "a", at: "2026-12-01 08:00:00", text: "Đạt" } };
		const call = async (m) => (m.endsWith("get_review") ? rv : { errors: [], warnings: { steps_without_resources: [] } });
		const a = load("approval.js", { "i18n.js": i18n, "api.js": { call, getList: async () => [] }, "names.js": names, "load.js": loadJs() }).useApproval();
		await a.open({ name: "QT-1" }, "Ban hành");
		return { conclusion: a.confirm.value.conclusion };
	},
	// N15: số đếm và nhãn từng dòng cùng một nguồn
	async runs() {
		const results = [{ name: "a", calc_status: "Thành công", warnings: ["x"] }, { name: "b", calc_status: "Lỗi", warnings: ["y"] }, { name: "c", calc_status: "Thành công", warnings: [] }, { name: "d", calc_status: "Cảnh báo", warnings: ["z"] }];
		const row = { name: "LT-1", status: "Đã tính", creation: "" };
		const o = load("views/finance/TcRuns.vue", { "i18n.js": i18n, "names.js": names, "load.js": loadJs(), "api.js": { getList: async () => [row], call: async () => ({ results, counts: {}, run: { run_warnings: [] } }) } }).default.setup({ arg: "LT-1", readOnly: true });
		await wait();
		return { groups: o.groups.value.map((g) => [g.key, g.count]), kinds: results.map(o.kindOf) };
	},
	// Trưởng khoa xác nhận nhiều dòng: mỗi lần gọi mang đúng mã bộ định mức và mã dòng
	async confirm_lines() {
		const sent = [];
		const view = { doc: { name: "DM-1", status: "Nháp", technical_service_name: "A" }, lines: [], steps: [], confirmable: ["L001", "L002"], blockers: [], set_blockers: [], actions: ["confirm_line"], options: {} };
		const call = async (m, args) => {
			if (m.endsWith(".confirm_line")) sent.push(args);
			return m.endsWith("get_norm_view") ? view : {};
		};
		const v = load("views/clinical/NormSet.vue", { "i18n.js": i18n, "names.js": names, "load.js": loadJs(), "api.js": { call, getList: async () => [] } }).default;
		const o = v.setup({ arg: "DM-1", screen: "tk.dm", readOnly: false, confirmMode: true }, { emit() {} });
		await wait();
		await o.confirmLines(["L001", "L002"]);
		return { sent, note: o.note.value };
	},
	// FEAT-040: dòng Phụ cấp theo ca xác nhận bằng hàm riêng (không ghi số phút, chức danh)
	async confirm_per_case() {
		const sent = [];
		const groups = [{ key: "LABOR", lines: [{ line_id: "L001", labor_basis: "TIME" }, { line_id: "L002", labor_basis: "PER_CASE", allowance_role: "PHU" }] }];
		const view = { doc: { name: "DM-1", status: "Nháp", technical_service_name: "A" }, meta: {}, groups, lines: [], steps: [], confirmable: ["L001", "L002"], blockers: [], set_blockers: [], actions: ["confirm_line"], options: {} };
		const call = async (m, args) => {
			if (args && args.line_id) sent.push([m.split(".").pop(), args.line_id]);
			return m.endsWith("get_norm_view") ? view : {};
		};
		const v = load("views/clinical/NormSet.vue", { "i18n.js": i18n, "names.js": names, "load.js": loadJs(), "api.js": { call, getList: async () => [] } }).default;
		const o = v.setup({ arg: "DM-1", screen: "tk.dm", readOnly: false, confirmMode: true }, { emit() {} });
		await wait();
		await o.confirmLines(["L001", "L002"]);
		return { sent, note: o.note.value };
	},
	// N1: thêm bước khi còn chữ chưa lưu ở phần khác thì chữ ở lại
	async add_step() {
		const section = { key: "indications", label: "Chỉ định", title: "Chỉ định", value: "cũ" };
		const doc = { name: "QT-1", can_edit: true, workflow_state: "Nháp", sections: [section], steps: [], citations: [], relations: {}, resources: [] };
		const sent = [];
		const call = async (m) => {
			if (m.endsWith(".add_step")) sent.push(m), doc.steps.push({ step_id: "S001", step_title: "Rửa tay", phase: "Thực hiện", description: "x" });
			if (m.endsWith("get_review")) return { comments_by_step: {}, comments_by_section: {}, comments_general: [], open_comments: 0, actions: [], returns: [] };
			return JSON.parse(JSON.stringify(doc));
		};
		const e = load("views/clinical/BsDraft.vue", { "i18n.js": i18n, "names.js": names, "load.js": loadJs(), "api.js": { call, getList: async () => [] } }).default.setup({ arg: "QT-1", readOnly: false }, { emit() {} });
		mount();
		await wait();
		flush();
		e.draft.indications = "chữ gõ dở";
		Object.assign(e.nstep, { title: "Rửa tay", desc: "x" });
		await e.addStep();
		await wait();
		flush();
		return { sent: sent.length, steps: e.p.value.steps.length, kept: e.draft.indications };
	},
	// L4: đếm riêng dòng thấp thật và dòng thấp do làm tròn
	async below() {
		let got = null;
		const call = async () => got;
		const of = async (...reasons) => {
			const items = reasons.map((why, i) => ({ name: "I" + i, below_cost: why ? 1 : 0, below_cost_reason: why }));
			got = { doc: { name: "PA-1", workflow_state: "Nháp", price_category: "" }, items, actions: [], summary: { count: items.length, below_cost: items.filter((i) => i.below_cost).length } };
			const v = load("views/finance/PriceProposal.vue", { "i18n.js": i18n, "names.js": names, "load.js": loadJs(), "api.js": { call, getList: async () => [] } }).default;
			const o = v.setup({ arg: "PA-1", readOnly: true, screen: "tc.gia.pa" }, { emit() {} });
			await wait();
			return o.below.value;
		};
		return { both: await of("rounding", "real", "rounding", ""), rounding: await of("rounding"), none: await of("") };
	},
	// L4: câu tóm tắt tách dòng thấp thật và dòng thấp do làm tròn; C12: bỏ mã, mã ngẫu nhiên
	text() {
		const f = load("format.js");
		const n = load("names.js", { "i18n.js": i18n, "api.js": {} });
		return { missing: n.boTenKyThuat('"K9" không tồn tại trong NC Department'), rule: f.boMa("Quy tắc BR-ADJ-003: đổi mặt hàng"), parens: f.boMa("Loại chi phí tạm (TBD-14)"), keep: f.boMa("Ống (5 ml)"), hash: f.maNgauNhien("k3f9a0b1c2"), code: f.maNgauNhien("DV-0001"), option: n.optionLabel("ON_COST"), type: n.doctypeLabel("NC Technical Service"), adj: n.ruleLabel("BR-ADJ-003"), other: n.ruleLabel("Khác") };
	},
	// N13: mọi kết quả chỉ khớp nội dung thì màn hình nói rõ, có một mục khớp tên thì không
	async sources() {
		let rows = [];
		const call = async (m) => (m.endsWith("search_extra_sources") ? rows : m.endsWith("find_existing") ? {} : { sources: [], ai_enabled: 1 });
		const o = load("views/clinical/BsNew.vue", { "i18n.js": i18n, "api.js": { call, getList: async () => [] }, "load.js": loadJs() }).default.setup({ arg: "", readOnly: false }, { emit() {} });
		await wait();
		const ask = async (r) => {
			rows = r;
			o.q.value = " huyết áp ";
			await o.find();
			return [o.contentOnly.value, o.asked.value];
		};
		return { none: await ask([]), content: await ask([{ name: "A", content_only: 1 }]), mixed: await ask([{ name: "A", content_only: 1 }, { name: "B", content_only: 0 }]) };
	},
};

(async () => {
	if (!run[scenario]) throw new Error("Không có kịch bản " + scenario);
	console.log(JSON.stringify(await run[scenario]()));
	process.exit(0);
})().catch((e) => {
	console.log(JSON.stringify({ crash: String(e && e.stack) }));
	process.exit(0);
});
