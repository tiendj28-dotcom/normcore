// N1: rời màn soạn quy trình khi còn chữ chưa lưu. Chạy NcApp.vue, BsDraft.vue, load.js thật.
// Dùng: node nc_leave_harness.js <kịch bản> → in JSON kết quả.
const { load, flush, mount, unmount } = require("./nc_app_loader.js");

const scenario = process.argv[2];
const listeners = {};
const DRAFT = "#bs.soan/QT-1";
let hash = DRAFT;
globalThis.window = {
	nc_boot: { boot: { personas: [{ key: "bs", home: "bs.viec" }], persona_cards: [], roles: ["NC Clinician"], screens: [] } },
	addEventListener: (k, f) => (listeners[k] ||= new Set()).add(f),
	removeEventListener: (k, f) => listeners[k] && listeners[k].delete(f),
	scrollTo: () => {},
};
const fire = (k, e) => [...(listeners[k] || [])].forEach((f) => f(e));
globalThis.location = {
	pathname: "/nc",
	search: "",
	get hash() { return hash; },
	set hash(v) {
		const next = v.startsWith("#") ? v : "#" + v;
		if (next === hash) return; // trình duyệt không bắn hashchange khi địa chỉ không đổi
		hash = next;
		fire("hashchange");
	},
};
globalThis.history = { replaceState: (_s, _t, url) => (hash = url.includes("#") ? url.slice(url.indexOf("#")) : "") };
globalThis.document = { addEventListener: () => {}, removeEventListener: () => {} };

const section = (key, title, html) => ({ key, label: title, title, html, content: html, value: html });
const step = { step_id: "S01", step_title: "Rửa tay", phase: "Chuẩn bị", description: "Rửa tay thường quy" };
const doc = { name: "QT-1", can_edit: scenario !== "read_only", workflow_state: "Nháp", sections: [section("indication", "Chỉ định", "cũ"), section("steps", "Các bước", "")], steps: [step], citations: [], relations: {}, resources: [] };
const stubs = {
	"views/index.js": { VIEWS: { "bs.soan": {}, "bs.viec": {} } },
	"api.js": { call: async (m) => (m.endsWith("get_procedure") ? doc : {}), getList: async () => [], NcError: class extends Error {} },
};

(async () => {
	const app = load("NcApp.vue", stubs).default.setup();
	mount();
	const editor = load("views/clinical/BsDraft.vue", stubs).default.setup({ arg: "QT-1", readOnly: false }, { emit: () => {} });
	mount();
	await new Promise((ok) => setTimeout(ok, 20));
	flush();
	const loaded = !!editor.p.value;
	if (["text", "stay", "leave", "close", "read_only"].includes(scenario)) editor.draft.indication = "chữ mới gõ";
	if (scenario === "step") editor.startEdit(step), (editor.edit.title = "Rửa tay phẫu thuật");
	if (scenario === "step_open") editor.startEdit(step); // mở bước ra xem, chưa đổi gì
	if (scenario === "new_step") editor.nstep.title = "Bước thêm";
	const out = { loaded };
	if (scenario === "close") {
		out.held = false;
		fire("beforeunload", { preventDefault: () => (out.held = true) });
	}
	location.hash = "#bs.viec";
	out.asked = !!app.leaving.value;
	out.parts = app.leaving.value ? app.leaving.value.parts : [];
	out.hash_while_asking = location.hash;
	out.screen_while_asking = app.screen.value;
	if (scenario === "stay") {
		app.leaving.value = null; // nút "Ở lại"
		out.kept = editor.draft.indication;
		location.hash = "#bs.viec"; // bấm đi lần nữa: phải hỏi lại
		out.asked_again = !!app.leaving.value;
	}
	if (scenario === "leave") {
		app.leave(); // nút "Rời đi, bỏ phần chưa lưu"
		unmount();
	}
	out.hash = location.hash;
	out.screen = app.screen.value;
	out.still_asking = !!app.leaving.value;
	console.log(JSON.stringify(out));
	process.exit(0);
})().catch((e) => {
	console.log(JSON.stringify({ crash: String(e && e.stack) }));
	process.exit(0);
});
