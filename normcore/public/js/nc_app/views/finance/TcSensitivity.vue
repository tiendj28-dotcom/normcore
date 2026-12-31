<template>
	<NcScreen :title="__('Phân tích độ nhạy')" :sub="d ? [d.service_name, d.department, d.run].join(' · ') : __('Tính thử giá thành với giả định khác, không lưu gì.')" :state="state" :error="error" @retry="reload">
		<section v-if="!arg" class="card" style="flex:1 1 560px">
			<h2>{{ __("Chọn dịch vụ trong một lần tính") }}</h2>
			<div class="tbar"><label>{{ __("Tìm") }}<input v-model="q" type="search" :placeholder="__('Dịch vụ, khoa hoặc lần tính')" /></label></div>
			<div class="tw"><table class="t">
				<thead><tr><th>{{ __("Dịch vụ") }}</th><th>{{ __("Khoa") }}</th><th>{{ __("Lần tính") }}</th><th></th></tr></thead>
				<tbody>
					<tr v-for="r in list.slice(start, start + 50)" :key="r.name"><td><NcName :name="r.technical_service_label" :code="r.technical_service" /></td><td>{{ r.department_label || r.department }}</td><td><NcName :name="r.costing_run_label" :code="r.costing_run" /></td><td><a class="b s" :href="'#tc.tg.dn/' + encodeURIComponent(r.name)">{{ __("Phân tích độ nhạy") }}</a></td></tr>
					<tr v-if="!list.length"><td colspan="4" class="mut">{{ __("Chưa có kết quả tính giá nào.") }}</td></tr>
				</tbody>
			</table></div>
			<NcPager :start="start" :total="list.length" @go="start = $event" />
		</section>
		<template v-else-if="d">
			<section class="card" style="flex:1 1 440px" @keydown.ctrl.enter.prevent="ready && run()">
				<h2>{{ __("Giả định") }}</h2>
				<p class="mut">{{ __("Chỉ sửa ô muốn thử. Ô giữ nguyên thì dùng số của lần tính.") }}</p>
				<div v-if="!d.inputs.systems.length" class="form-grid"><label>{{ __("Sản lượng mỗi năm") }}<input v-model="f.volume" type="text" inputmode="decimal" /><small class="mut">{{ __("gốc {0}", [nq(d.inputs.volume)]) }}</small></label></div>
				<template v-if="d.inputs.systems.length">
					<h3>{{ __("Số kết quả người bệnh mỗi năm") }}</h3>
					<div class="form-grid"><label v-for="s in d.inputs.systems" :key="s.test_system">{{ s.test_system }}<input v-model="f.systems[s.test_system]" type="text" inputmode="decimal" /><small class="mut">{{ __("gốc {0}", [nq(s.qbn)]) }}</small></label></div>
				</template>
				<label v-if="d.inputs.items.length > 10">{{ __("Tìm mặt hàng, chức danh, máy") }}<input v-model="find" type="search" /></label>
				<template v-for="g in prices" :key="g.title">
					<h3>{{ g.title }}</h3>
					<div class="form-grid"><label v-for="i in g.rows" :key="i.item">{{ names[i.item] || i.item_name }}{{ i.uom ? " (" + i.uom + ")" : "" }}<input v-model="f.prices[i.item]" type="text" inputmode="decimal" /><small class="mut">{{ i.purchase_price == null ? __("gốc: chưa có giá") : __("gốc {0}", [dg(i.purchase_price)]) }}</small></label></div>
				</template>
				<template v-if="d.inputs.equipments.length">
					<h3>{{ __("Hình thức có máy") }}</h3>
					<div v-for="e in d.inputs.equipments" :key="e.equipment" class="form-grid">
						<label>{{ names[e.equipment] || e.equipment }}<select v-model="f.modes[e.equipment].mode"><option v-for="m in d.modes" :key="m" :value="m">{{ m }}</option></select><small class="mut">{{ __("gốc {0}", [e.mode || "—"]) }}{{ e.contract_cost ? " · " + dg(e.contract_cost) : "" }}</small></label>
						<label v-if="NEED_COST.includes(f.modes[e.equipment].mode)">{{ __("Chi phí hợp đồng mỗi năm (đ)") }}<input v-model="f.modes[e.equipment].contract_cost" type="text" inputmode="decimal" /></label>
					</div>
				</template>
				<p v-if="note" class="note e pre" role="alert">{{ note }}</p>
				<div class="bs"><button type="button" class="b" :disabled="busy" @click="fill">{{ __("Về số gốc") }}</button><button type="button" class="b p" :disabled="!ready" title="Ctrl+Enter" @click="run">{{ busy ? __("Đang tính…") : __("Tính thử") }}</button></div>
				<p v-if="wrong" class="note w">{{ __("Số không hợp lệ: {0}", [wrong]) }}</p>
			</section>
			<section class="card" style="flex:1 1 440px">
				<h2>{{ __("Kết quả") }}</h2>
				<p v-if="out && out.trial.status === 'Lỗi'" class="note e pre" role="alert">{{ __("Không tính được với giả định này: {0}", [out.trial.message || "—"]) }}</p>
				<div class="tw"><table class="t">
					<thead><tr><th></th><th class="num">{{ __("Lần tính") }}</th><th class="num">{{ __("Tính thử") }}</th><th class="num">{{ __("Chênh") }}</th></tr></thead>
					<tbody>
						<tr v-for="r in rows" :key="r.label"><td>{{ r.label }}</td><td class="num">{{ dg(r.origin) }}</td><td class="num">{{ out ? dg(r.trial) : "—" }}</td><td class="num">{{ r.diff == null ? "" : (r.diff > 0 ? "+" : "") + dg(r.diff) + (r.pct == null ? "" : " · " + pc(r.pct)) }}</td></tr>
					</tbody>
				</table></div>
				<div v-if="out && out.systems.length" class="tw"><table class="t">
					<thead><tr><th>{{ __("Hệ thống xét nghiệm") }}</th><th class="num">{{ __("Hệ số k gốc") }}</th><th class="num">{{ __("Hệ số k thử") }}</th><th class="num">{{ __("Trực tiếp gốc") }}</th><th class="num">{{ __("Trực tiếp thử") }}</th></tr></thead>
					<tbody><tr v-for="s in out.systems" :key="s.test_system"><td>{{ s.test_system }}</td><td class="num">{{ nk(s.k_origin) }}</td><td class="num">{{ nk(s.k_trial) }}</td><td class="num">{{ dg(s.direct_origin) }}</td><td class="num">{{ dg(s.direct_trial) }}</td></tr></tbody>
				</table></div>
				<ul v-if="out && out.warnings.length" class="note w"><li v-for="(w, i) in out.warnings" :key="i">{{ w }}</li></ul>
				<p class="mut">{{ out ? out.note : __("Sửa giả định rồi bấm Tính thử.") }}</p>
				<p><a class="b" href="#tc.tg.dn">{{ __("Chọn dịch vụ khác") }}</a> <a class="b" :href="recordOf('NC Service Cost', arg)">{{ __("Bảng giải trình") }}</a></p>
			</section>
		</template>
	</NcScreen>
</template>

<script>
import { computed, reactive, ref, watch } from "vue";
import NcScreen from "../../components/NcScreen.vue";
import NcName from "../../components/NcName.vue";
import NcPager from "../../components/NcPager.vue";
import { call, getList } from "../../api.js";
import { readNumber, writeNumber } from "../../fields.js";
import { useLoad, useWork } from "../../load.js";
import { nameMap, withNames } from "../../names.js";
import { recordOf } from "../../routes.js";
import { dg, nk, nq, pc } from "../../format.js";
import { __ } from "../../i18n.js";

const NEED_COST = ["Thuê", "Liên doanh, liên kết"];
const LABELS = { LABOR: "Nhân công", DRUG: "Thuốc, hóa chất", SUPPLY: "Vật tư", EQUIPMENT: "Thiết bị", INFRA: "Phòng, hạ tầng", UTILITY: "Điện, nước, tiện ích" };
// tc.tg.dn/<kết quả> (SCR-DSK-040, FR-COST-030; NORM-115 T61): get_sensitivity_base, run_sensitivity; không ghi, không tính ở client.
export default {
	name: "TcSensitivity",
	components: { NcScreen, NcName, NcPager },
	props: { arg: { type: String, default: "" } },
	setup(props) {
		const f = reactive({ volume: "", systems: {}, prices: {}, modes: {} });
		const out = ref(null);
		const names = ref({}); // tên chức danh, phòng, thiết bị: API chỉ trả mã
		const { state, data, error, reload } = useLoad(async () => {
			if (props.arg) {
				const r = await call("normcore.api.costing.get_sensitivity_base", { service_cost: props.arg });
				const codes = [...r.inputs.items.filter((i) => !i.uom).map((i) => i.item), ...r.inputs.equipments.map((e) => e.equipment)];
				names.value = Object.assign({}, ...(await Promise.all([nameMap("NC Job Title", "job_title_name", codes), nameMap("NC Room", "room_name", codes), nameMap("NC Equipment", "equipment_name", codes)])));
				return r;
			}
			// Trưởng khoa không đọc được NC Costing Run: danh sách lấy từ kết quả của khoa; máy chủ kiểm trạng thái khi mở.
			const rows = await getList("NC Service Cost", { calc_status: ["!=", "Lỗi"] }, ["name", "technical_service", "department", "costing_run"], { order_by: "modified desc", limit_page_length: 0 });
			return withNames(rows, ["technical_service", "department", "costing_run"]);
		});
		const d = computed(() => (props.arg ? data.value : null));
		const plain = (v) => writeNumber({}, v);
		const money = (v) => writeNumber({ money: true }, v);
		const base = () => {
			const i = d.value.inputs;
			return {
				volume: plain(i.volume),
				systems: Object.fromEntries(i.systems.map((s) => [s.test_system, plain(s.qbn)])),
				prices: Object.fromEntries(i.items.map((x) => [x.item, money(x.purchase_price)])),
				modes: Object.fromEntries(i.equipments.map((e) => [e.equipment, { mode: e.mode, contract_cost: money(e.contract_cost) }])),
			};
		};
		const fill = () => (Object.assign(f, base()), (out.value = null));
		watch(d, (v) => v && fill(), { immediate: true });
		// Chỉ gửi ô đã đổi so với số gốc.
		const overrides = computed(() => {
			if (!d.value) return {};
			const b = base();
			const diff = (now, was) => Object.fromEntries(Object.entries(now).filter(([k, v]) => v !== was[k]).map(([k, v]) => [k, readNumber(v)]));
			const o = {};
			if (f.volume !== b.volume) o.volume = readNumber(f.volume);
			const sv = diff(f.systems, b.systems);
			const pr = diff(f.prices, b.prices);
			const md = Object.fromEntries(Object.entries(f.modes).filter(([k, v]) => v.mode !== b.modes[k].mode || (NEED_COST.includes(v.mode) && v.contract_cost !== b.modes[k].contract_cost)).map(([k, v]) => [k, { mode: v.mode, ...(NEED_COST.includes(v.mode) ? { contract_cost: readNumber(v.contract_cost) } : {}) }]));
			if (Object.keys(sv).length) o.system_volumes = sv;
			if (Object.keys(pr).length) o.prices = pr;
			if (Object.keys(md).length) o.equipment_modes = md;
			return o;
		});
		const { busy, note, work } = useWork();
		const q = ref("");
		const start = ref(0);
		const find = ref("");
		const has = (i) => !find.value.trim() || [names.value[i.item], i.item_name, i.item].join(" ").toLowerCase().includes(find.value.trim().toLowerCase());
		watch(q, () => (start.value = 0));
		const wrong = computed(() => {
			const o = overrides.value;
			const bad = [];
			if ("volume" in o && !(o.volume > 0)) bad.push(__("sản lượng"));
			Object.entries({ ...(o.system_volumes || {}), ...(o.prices || {}) }).forEach(([k, v]) => isNaN(v) && bad.push(k));
			Object.entries(o.equipment_modes || {}).forEach(([k, v]) => "contract_cost" in v && isNaN(v.contract_cost) && bad.push(k));
			return bad.join(", ");
		});
		return {
			names,
			prices: computed(() => [
				{ title: __("Giá mua (đ)"), rows: d.value.inputs.items.filter((i) => i.uom && has(i)) },
				{ title: __("Đơn giá nhân công, máy, phòng (đ)"), rows: d.value.inputs.items.filter((i) => !i.uom && has(i)) },
			].filter((g) => g.rows.length)),
			state, error, reload, d, f, out, fill, busy, note, q, start, NEED_COST, find, recordOf, dg, nk, nq, pc, __,
			wrong, ready: computed(() => !busy.value && Object.keys(overrides.value).length > 0 && !wrong.value),
			rows: computed(() => {
				const o = d.value.origin;
				const t = (out.value && out.value.trial) || {};
				const x = (out.value && out.value.diff && out.value.diff.rows) || {};
				const row = (label, k, a, b) => ({ label, origin: a, trial: b, ...(x[k] || {}) });
				return [
					...Object.keys(o.by_component || {}).map((k) => row(__(LABELS[k] || k), k, o.by_component[k], (t.by_component || {})[k])),
					row(__("Chi phí phân bổ"), "alloc_total", o.alloc_total, t.alloc_total),
					row(__("Giá thành đầy đủ"), "full_cost", o.full_cost, t.full_cost),
					row(__("Giá tính"), "calculated_price", o.calculated_price, t.calculated_price),
					row(__("Giá làm tròn"), "rounded_price", o.rounded_price, t.rounded_price),
				];
			}),
			run: () => work(async () => (out.value = await call("normcore.api.costing.run_sensitivity", { service_cost: props.arg, overrides: overrides.value }))),
			list: computed(() => {
				const t = q.value.trim().toLowerCase();
				return !props.arg && data.value ? data.value.filter((r) => !t || Object.values(r).join(" ").toLowerCase().includes(t)) : [];
			}),
		};
	},
};
</script>
