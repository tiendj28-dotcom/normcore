<template>
	<NcScreen :title="__('Bàn so sánh giá')" :sub="__('Giá tính của từng dịch vụ so với giá tham chiếu.')" :state="state" :error="error" :read-only="readOnly" @retry="reload">
		<section class="card" style="flex:1 1 100%">
			<div class="tbar"><label>{{ __("Lần tính giá") }}<select v-model="run"><option value="">—</option><option v-if="run && !runs.some((r) => r.name === run)" :value="run">{{ run }}</option><option v-for="r in runs" :key="r.name" :value="r.name">{{ r.title || r.name }} · {{ r.name }}{{ r.status ? " · " + r.status : "" }}{{ r.based_on_run ? " · " + __("Kịch bản") : "" }}</option></select></label></div>
			<p v-if="note" class="note e pre" role="alert">{{ note }}</p>
			<p v-if="!runs.length && !run" class="mut">{{ __("Chưa có lần tính giá nào đã tính xong mà bạn xem được.") }}</p>
			<template v-if="cmp">
				<p v-if="cmp.run.based_on_run" class="note w"><strong>{{ __("Đang xem một kịch bản điều chỉnh.") }}</strong> {{ __("Gợi ý và quyết định làm ở lần tính gốc.") }} <a :href="'#tc.gia.ss/' + encodeURIComponent(cmp.run.based_on_run)">{{ __("Mở lần tính gốc {0}", [cmp.run.based_on_run]) }}</a></p>
				<p class="mut">{{ __("Ngày tính giá {0} · loại giá {1} · bộ tham số {2} · ngưỡng lệch {3}% · lấy giá trong {4} tháng · cần ít nhất {5} cơ sở.", [ngay(cmp.run.costing_date), cat || cmp.run.price_category, cmp.run.parameter_set, n2(cmp.run.tolerance), cmp.run.window_months, cmp.run.min_facilities]) }}</p>
				<p v-if="cmp.cpi.warning" class="note w">{{ cmp.cpi.warning }} <a v-if="finance" :href="'#tc.gia.tc/cpi:+month=' + String(cmp.cpi.target_month).slice(0, 10)">{{ __("Nhập chỉ số giá của tháng này") }}</a></p>
				<p v-else-if="cmp.cpi.label" class="note">{{ cmp.cpi.label }}</p>
				<details :open="!!picked"><summary>{{ __("Lọc cơ sở tham chiếu") }}{{ picked ? " (" + picked + ")" : "" }}</summary>
					<div class="form-grid">
						<fieldset v-for="g in OPTS" :key="g[0]"><legend>{{ g[2] }}</legend>
							<label v-for="o in cmp.filter_options[g[1]]" :key="o"><input v-model="f[g[0]]" type="checkbox" :value="o" @change="load" /> {{ o }}</label>
							<span v-if="!cmp.filter_options[g[1]].length" class="mut">{{ __("Chưa có dữ liệu") }}</span>
						</fieldset>
					</div>
					<button v-if="picked" type="button" class="b s" @click="clear">{{ __("Bỏ lọc") }}</button>
				</details>
				<div class="tbar">
					<label>{{ __("Tìm") }}<input v-model="q" type="search" :placeholder="__('Dịch vụ hoặc khoa')" /></label>
					<label><input v-model="only" type="checkbox" /> {{ __("Chỉ dịch vụ vượt ngưỡng") }}</label>
					<label><input v-model="f.adjusted" type="checkbox" :disabled="!cmp.cpi.available" @change="load" /> {{ __("Quy giá tham chiếu về tháng tính giá theo chỉ số giá") }}</label>
				</div>
				<p v-if="rows.length && !rows.some((r) => r.count)" class="note">{{ __("Chưa có giá tham chiếu nào đã xác nhận cùng loại giá trong thời gian so sánh.") }} <a v-if="finance" href="#tc.gia.tc">{{ __("Nhập giá tham chiếu") }}</a></p>
				<div class="tw" :aria-busy="busy ? 'true' : 'false'">
					<table class="t">
						<thead><tr><th v-for="c in COLS" :key="c[0]" :class="c[2] ? 'num' : ''" :aria-sort="sort.by === c[0] ? (sort.desc ? 'descending' : 'ascending') : null"><button type="button" class="b s" @click="order(c[0])">{{ c[1] }}{{ sort.by === c[0] ? (sort.desc ? " ↓" : " ↑") : "" }}</button></th><th>{{ __("Vị trí trong khoảng giá") }}</th><th v-if="sc" class="num">{{ __("Giá kịch bản") }}</th><th>{{ __("Gợi ý") }}</th><th></th></tr></thead>
						<tbody>
							<tr v-for="(r, i) in shown" :key="r.service_cost" :class="{ on: sel === r.service_cost }">
								<td><NcName :name="r.service_name" :code="r.technical_service" /></td><td>{{ r.department_label || r.department }}</td><td class="num">{{ dg(r.calculated_price) }}</td><td class="num">{{ n0(r.count) }}</td>
								<td class="num">{{ r.sufficient ? dg(r.median) : "—" }}<small v-if="r.sufficient && r.raw" class="mut"> {{ __("gốc {0}", [dg(r.raw.median)]) }}</small></td>
								<td class="num"><span :class="r.exceeds ? 'tag w' : ''">{{ r.sufficient && r.deviation_pct != null ? sign(r.deviation_pct) + "%" : "—" }}</span></td>
								<td>
									<template v-if="r.sufficient">
										<div v-if="Number(r.max) > Number(r.min)" class="rb" role="img" :aria-label="__('Thấp nhất {0}, trung vị {1}, cao nhất {2}, giá viện {3}', [dg(r.min), dg(r.median), dg(r.max), dg(r.calculated_price)])"><i class="ln"></i><i class="md" :style="{ left: at(r.median, r) + '%' }"></i><i class="us" :class="{ w: r.exceeds }" :style="{ left: at(r.calculated_price, r) + '%' }"></i></div>
										<small class="mut">{{ dg(r.min) }} – {{ dg(r.max) }}</small>
									</template>
									<small v-else class="mut">{{ r.label || __("Chưa đủ dữ liệu so sánh") }}</small>
									<span v-if="r.adjusted_missing" class="tag w">{{ __("{0} giá thiếu chỉ số", [r.adjusted_missing]) }}</span>
								</td>
								<td v-if="sc" class="num"><template v-if="alt[r.technical_service + '|' + r.department]">{{ dg(alt[r.technical_service + "|" + r.department].scenario_price) }}<small v-if="alt[r.technical_service + '|' + r.department].diff" class="mut"> {{ sign(alt[r.technical_service + "|" + r.department].diff_pct) }}%</small></template><template v-else>—</template></td>
								<td><template v-for="(n, k) in r.suggestion_counts" :key="k"><span v-if="n" class="tag" :class="k === 'Mới' ? 't' : ''">{{ SHORT[k] || k }}: {{ n }}</span></template></td>
								<td><button :ref="(el) => (btns[i] = el)" type="button" class="b s" :aria-pressed="sel === r.service_cost" @click="open(r)" @keydown.down.prevent="move(i + 1)" @keydown.up.prevent="move(i - 1)">{{ __("Chi tiết") }}</button></td>
							</tr>
							<tr v-if="!shown.length"><td :colspan="COLS.length + (sc ? 4 : 3)" class="mut">{{ rows.length ? __("Không có dịch vụ nào khớp bộ lọc.") : __("Lần tính chưa có dịch vụ nào để so sánh.") }}</td></tr>
						</tbody>
					</table>
				</div>
				<p v-if="rows.length" class="mut sm">{{ __("Chấm tròn là giá của viện, vạch dọc là trung vị. Ở cột Chi tiết, dùng phím mũi tên lên, xuống để chuyển dòng, Enter để mở.") }}</p>
			</template>
		</section>
		<PriceDetail v-if="cur" :key="sel" :cur="cur" :args="args" :stamp="stamp" :run="run" :finance="finance" :read-only="readOnly" @changed="afterDecision" />
		<PriceScenario v-if="cmp && !cmp.run.based_on_run" :key="run" :run="run" :sc="sc" :read-only="readOnly" @changed="loadScenario" />
	</NcScreen>
</template>

<script>
import { computed, reactive, ref, watch } from "vue";
import NcScreen from "../../components/NcScreen.vue";
import NcName from "../../components/NcName.vue";
import PriceDetail from "./PriceDetail.vue";
import PriceScenario from "./PriceScenario.vue";
import { call, getList } from "../../api.js";
import { nameMap, withNames } from "../../names.js";
import { useLoad, useWork } from "../../load.js";
import { dg, n0, n2, ngay } from "../../format.js";
import { __ } from "../../i18n.js";

// Lần tính mà người dùng xem được. Vai không đọc được NC Costing Run (trưởng khoa) lấy mã từ kết quả của khoa mình.
async function readableRuns() {
	try {
		const rows = await getList("NC Costing Run", { status: ["in", ["Đã tính", "Đã khóa"]] }, ["name", "title", "status", "based_on_run"], { order_by: "modified desc", limit_page_length: 0 });
		if (rows.length) return rows;
	} catch (e) {
		if (e.kind !== "perm") throw e;
	}
	const costs = await getList("NC Service Cost", null, ["costing_run"], { order_by: "modified desc", limit_page_length: 0 });
	return [...new Set(costs.map((c) => c.costing_run).filter(Boolean))].map((name) => ({ name }));
}
// tc.gia.ss/<lần tính> (SCR-DSK-026; NORM-115 C11, T5, T62): price_compare.get_comparison, scenario.get_open_scenario.
// Client chỉ tính vị trí vẽ trên thanh, không tính giá.
export default {
	name: "PriceCompare",
	components: { NcScreen, NcName, PriceDetail, PriceScenario },
	props: { arg: { type: String, default: "" }, readOnly: Boolean },
	setup(props) {
		const { state, data, error, reload } = useLoad(readableRuns);
		const run = ref(props.arg);
		// Vào từ menu: mở luôn lần tính gốc mới nhất.
		watch(data, (v) => v && v.length && !run.value && (run.value = (v.find((r) => !r.based_on_run) || v[0]).name));
		const f = reactive({ provinces: [], levels: [], ownerships: [], adjusted: false });
		const cmp = ref(null);
		const cat = ref("");
		const rows = ref([]);
		const sc = ref(null);
		const sel = ref("");
		const stamp = ref(0);
		const q = ref("");
		const only = ref(false);
		const sort = reactive({ by: "deviation_pct", desc: true });
		const btns = ref([]);
		const { busy, note, work } = useWork();
		const args = computed(() => ({ provinces: f.provinces, levels: f.levels, ownerships: f.ownerships, use_adjusted: f.adjusted ? 1 : 0 }));
		let token = 0;
		const load = () => {
			const my = ++token;
			return work(async () => {
				const r = await call("normcore.api.price_compare.get_comparison", { run: run.value, ...args.value });
				const [named, cats] = await Promise.all([withNames(r.rows, ["department"]), nameMap("NC Price Category", "category_name", [r.run.price_category])]);
				if (my !== token) return;
				cmp.value = r;
				cat.value = cats[r.run.price_category] || "";
				rows.value = named;
				stamp.value++;
			});
		};
		const loadScenario = async () => {
			const want = run.value;
			const r = await call("normcore.api.scenario.get_open_scenario", { run: want }).catch(() => null);
			if (want === run.value) sc.value = r;
		};
		watch(run, async (v) => {
			token++;
			cmp.value = sc.value = null;
			rows.value = [];
			sel.value = note.value = "";
			Object.assign(f, { provinces: [], levels: [], ownerships: [], adjusted: false });
			if (!v) return;
			await load();
			// Mặc định so theo giá đã quy đổi khi có chỉ số giá của tháng tính (như màn cũ).
			if (run.value === v && cmp.value && cmp.value.cpi.available) {
				f.adjusted = true;
				await load();
			}
			if (run.value === v && cmp.value) await loadScenario();
		}, { immediate: true });
		const val = (r) => {
			const x = r[sort.by];
			if (["service_name", "department"].includes(sort.by)) return String(r[sort.by + "_label"] || x || "");
			if (x == null || (["median", "deviation_pct"].includes(sort.by) && !r.sufficient)) return null;
			return sort.by === "deviation_pct" ? Math.abs(Number(x)) : Number(x);
		};
		return {
			state, error, reload, run, runs: computed(() => data.value || []), f, cmp, cat, rows, sc, sel, stamp, q, only, sort, btns, busy, note, args, load, loadScenario, dg, n0, n2, ngay, __,
			OPTS: [["provinces", "provinces", __("Tỉnh, thành phố")], ["levels", "levels", __("Cấp chuyên môn")], ["ownerships", "ownerships", __("Hình thức sở hữu")]],
			COLS: [["service_name", __("Dịch vụ")], ["department", __("Khoa")], ["calculated_price", __("Giá tính"), 1], ["count", __("Số cơ sở"), 1], ["median", __("Trung vị"), 1], ["deviation_pct", __("Lệch trung vị"), 1]],
			SHORT: { "Đã chuyển yêu cầu sửa quy trình": __("Chuyển sửa quy trình") },
			finance: ((window.nc_boot.boot || {}).personas || []).some((p) => p.key === "tc" && !p.view_only) && !props.readOnly,
			cur: computed(() => rows.value.find((r) => r.service_cost === sel.value) || null),
			picked: computed(() => f.provinces.length + f.levels.length + f.ownerships.length),
			clear: () => (Object.assign(f, { provinces: [], levels: [], ownerships: [] }), load()),
			alt: computed(() => Object.fromEntries(((sc.value && sc.value.rows) || []).map((r) => [r.technical_service + "|" + r.department, r]))),
			sign: (v) => (Number(v) > 0 ? "+" : "") + n2(v),
			at: (v, r) => Math.min(100, Math.max(0, ((v - r.min) / (r.max - r.min)) * 100)),
			order: (by) => (sort.by === by ? (sort.desc = !sort.desc) : Object.assign(sort, { by, desc: !["service_name", "department"].includes(by) })),
			shown: computed(() => {
				const t = q.value.trim().toLowerCase();
				const out = rows.value.filter((r) => (!only.value || r.exceeds) && (!t || [r.service_name, r.technical_service, r.department, r.department_label].join(" ").toLowerCase().includes(t)));
				// Dòng thiếu số luôn đứng cuối, dù sắp chiều nào.
				return out.sort((a, b) => {
					const [x, y] = [val(a), val(b)];
					if (x === null || y === null) return (x === null) - (y === null);
					return (typeof x === "string" ? x.localeCompare(y, "vi") : x - y) * (sort.desc ? -1 : 1);
				});
			}),
			move: (i) => btns.value[i] && btns.value[i].focus(),
			open: (r) => (sel.value = sel.value === r.service_cost ? "" : r.service_cost),
			afterDecision: async () => {
				await load();
				await loadScenario();
			},
		};
	},
};
</script>
