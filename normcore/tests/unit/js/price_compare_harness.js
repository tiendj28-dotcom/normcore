// Chạy hành vi thật của PriceCompare.vue (khối <script>) trong Node, không cần Vue hay trình duyệt.
// frappe.call giả lập trả về đối tượng kiểu jQuery Deferred: có then/catch nhưng KHÔNG có finally.
// Dùng: node price_compare_harness.js <PriceCompare.vue> <kịch bản>  → in JSON kết quả.
const fs = require("fs");

const src = fs.readFileSync(process.argv[2], "utf8");
const scenario = process.argv[3];
const script = src.match(/<script>([\s\S]*?)<\/script>/)[1].replace("export default", "return");
const component = new Function(script)();

const consoleErrors = [];
console.error = (...a) => consoleErrors.push(a.map(String).join(" "));
process.on("unhandledRejection", (e) => consoleErrors.push("unhandledRejection: " + e));

function deferred(p) {
	return {
		then: (a, b) => deferred(p.then(a, b)),
		catch: (f) => deferred(p.catch(f)),
		done: (f) => deferred(p.then(f)),
		fail: (f) => deferred(p.catch(f)),
	};
}

const RUN = "TG-2026-018";
const SERVICE = "SC-1";
const comparison = () => ({
	run: { name: RUN, based_on_run: null },
	cpi: { available: false },
	rows: [{ service_cost: SERVICE, technical_service: "DV1", department: "KH1", service_name: "Dịch vụ 1" }],
});
const openScenario = () => ({ name: "TG-2026-019", change_count: 2, created_on: "2026-12-01", rows: [], warnings: [], can_create: true });
const state = { calls: [], failMethod: "", noScenario: false, msgprints: [], detailCalls: [] };
const serverError = () => ({ _server_messages: JSON.stringify([JSON.stringify({ message: "Lỗi máy chủ" })]) });

globalThis.__ = (s, args) => (args ? s.replace(/\{(\d+)\}/g, (_, i) => args[i]) : s);
globalThis.normcore = { fmt: { num: (v) => String(v), money: (v) => String(v), date: (v) => String(v) } };
globalThis.frappe = {
	call(opts) {
		const m = opts.method.split(".").pop();
		state.calls.push(m);
		const p = new Promise((resolve, reject) => {
			setTimeout(() => {
				if (m === state.failMethod) {
					const r = serverError();
					if (opts.error) opts.error(r);
					return reject({ responseJSON: r });
				}
				const out = {
					get_comparison: comparison(),
					get_open_scenario: state.noScenario ? null : openScenario(),
					create_scenario: { name: "TG-2026-020" },
				}[m];
				resolve({ message: out === undefined ? {} : out });
			}, 0);
		});
		return deferred(p);
	},
	confirm: (msg, yes) => yes(),
	msgprint: (o) => state.msgprints.push(o),
	model: { can_create: () => true },
	user: { has_role: () => true },
	db: { get_list: () => Promise.resolve([]) },
};

function makeVm(run) {
	const vm = Object.assign({}, component.data.call({ initialRun: run }));
	for (const [k, f] of Object.entries(component.methods)) vm[k] = f.bind(vm);
	vm.openDetail = (code) => state.detailCalls.push(code);
	vm.loadRuns = () => state.calls.push("loadRuns");
	return vm;
}

const settle = () => new Promise((res) => setTimeout(res, 20));

async function main() {
	const vm = makeVm(scenario === "no_run" ? "" : RUN);
	if (scenario === "comparison_error") state.failMethod = "get_comparison";
	if (scenario === "scenario_api_error") state.failMethod = "get_open_scenario";
	if (scenario === "open_no_scenario") state.noScenario = true;
	if (scenario === "keep_selected") {
		vm.selected = SERVICE;
		await vm.load(RUN);
	} else {
		component.mounted.call(vm);
	}
	await settle();
	if (scenario === "new_scenario") {
		vm.newScenario();
		await settle();
	}
	console.log(
		JSON.stringify({
			error: vm.error,
			scenarioLoading: vm.scenarioLoading,
			scenario: vm.scenario,
			showScenario: vm.showScenario,
			selected: vm.selected,
			detailCalls: state.detailCalls,
			msgprints: state.msgprints,
			calls: state.calls,
			consoleErrors,
		})
	);
}
main().catch((e) => {
	console.log(JSON.stringify({ crash: String(e), consoleErrors }));
});
