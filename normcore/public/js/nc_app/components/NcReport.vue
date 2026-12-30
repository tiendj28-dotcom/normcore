<template>
	<NcScreen :title="title" :sub="sub" :state="state" :error="error" :read-only="readOnly" @retry="reload">
		<section class="card" style="flex:1 1 560px">
			<div v-if="fromRun" class="tbar"><label>{{ __("Lần tính giá") }}<select v-model="run" @change="fill"><option value="">—</option><option v-for="r in runs" :key="r.name" :value="r.name">{{ r.title || r.name }} · {{ r.name }} · {{ r.status }}</option></select></label></div>
			<form v-if="fields.length" class="tbar" @submit.prevent="applied++">
				<template v-for="f in fields" :key="f[0]">
					<NcPicker v-if="f[3]" v-model="values[f[0]]" :doctype="f[3].doctype" :title-field="f[3].titleField || ''" :label="__(f[1])" />
					<label v-else>{{ __(f[1]) }} <input v-model="values[f[0]]" :type="f[2] || 'text'" /></label>
				</template>
				<button type="submit" class="b">{{ __("Xem") }}</button>
			</form>
			<p v-if="message" class="note">{{ message }}</p>
			<div class="tw">
				<table class="t">
					<thead><tr><th v-for="c in cols" :key="c.fieldname" :class="c.num ? 'num' : ''">{{ c.label }}</th></tr></thead>
					<tbody>
						<tr v-for="(r, i) in rows" :key="i">
							<td v-for="c in cols" :key="c.fieldname" :class="c.num ? 'num' : ''">{{ show(r[c.fieldname], c) }}</td>
						</tr>
						<tr v-if="!rows.length"><td :colspan="cols.length || 1" class="mut">{{ fromRun && !run ? __("Chọn một lần tính giá để kiểm tra.") : emptyText || (fromRun ? __("Không còn thiếu gì trong các khoa của lần tính này.") : __("Không có dữ liệu.")) }}</td></tr>
					</tbody>
				</table>
			</div>
			<slot name="extra" />
			<p v-if="rows.length"><button type="button" class="b" :disabled="busy" @click="excel">{{ __("Tải Excel") }}</button> <span v-if="note" class="note e" role="alert">{{ note }}</span></p>
		</section>
	</NcScreen>
</template>

<script>
import { computed, reactive, ref } from "vue";
import NcScreen from "./NcScreen.vue";
import NcPicker from "./NcPicker.vue";
import { getList, runReport } from "../api.js";
import { useLoad, useWork } from "../load.js";
import { n0, n2, ngay } from "../format.js";
import { __ } from "../i18n.js";
import { download } from "../upload.js";

// Màn hình báo cáo chỉ đọc: frappe.desk.query_report.run; số liệu nguyên từ server, client chỉ định dạng.
const NUM = new Set(["Currency", "Float", "Int", "Percent"]);
export default {
	name: "NcReport",
	components: { NcScreen, NcPicker },
	props: {
		report: { type: String, required: true },
		title: String,
		sub: { type: String, default: "" },
		emptyText: { type: String, default: "" },
		fields: { type: Array, default: () => [] }, // [[khóa bộ lọc, nhãn, kiểu input]]
		arg: { type: String, default: "" }, // lần tính mở sẵn
		readOnly: Boolean,
		fromRun: Boolean, // lấy bộ lọc từ một lần tính giá (NORM-115 G22)
		preset: { type: Object, default: () => ({}) }, // bộ lọc điền sẵn
	},
	setup(props) {
		const values = reactive({ ...props.preset });
		const filters = () => Object.fromEntries(Object.entries(values).filter(([, v]) => v));
		const { busy, note, work } = useWork();
		const applied = ref(0);
		const run = ref("");
		const runs = ref([]);
		const FROM = ["fiscal_year", "parameter_set", "price_category", "costing_date", "volume_scenario", "compliance_allocation_mode"];
		const fill = () => {
			const r = runs.value.find((x) => x.name === run.value);
			FROM.forEach((k) => (values[k] = r ? r[k] : ""));
			applied.value++;
		};
		const { state, data, error, reload } = useLoad(async () => {
			if (props.fromRun && !runs.value.length) {
				runs.value = await getList("NC Costing Run", { based_on_run: ["is", "not set"] }, ["name", "title", "status", ...FROM], { order_by: "creation desc", limit_page_length: 0 });
				const pick = runs.value.find((r) => r.name === props.arg) || runs.value[0];
				run.value = pick ? pick.name : "";
				if (pick) FROM.forEach((k) => (values[k] = pick[k]));
			}
			return runReport(props.report, filters());
		}, [applied]);
		const cols = computed(() =>
			((data.value && data.value.columns) || []).map((c) =>
				typeof c === "string" ? { fieldname: c, label: c } : { ...c, num: NUM.has(c.fieldtype) }
			)
		);
		const rows = computed(() => ((data.value && data.value.result) || []).filter((r) => r && !Array.isArray(r)));
		const show = (v, c) => {
			if (v == null || v === "") return "";
			if (c.fieldtype === "Currency") return n0(v);
			if (c.fieldtype === "Float" || c.fieldtype === "Percent") return n2(v);
			if (c.fieldtype === "Date") return ngay(v);
			return v;
		};
		// Tệp do Frappe dựng, cùng quyền xuất với báo cáo gốc.
		const excel = () => work(() => download("frappe.desk.query_report.export_query", { report_name: props.report, file_format_type: "Excel", filters: JSON.stringify(filters()), visible_idx: JSON.stringify(data.value.result.map((_, i) => i)) }));
		return { run, runs, fill, values, applied, state, error, reload, cols, rows, show, busy, note, excel, message: computed(() => (data.value && data.value.message) || ""), __ };
	},
};
</script>
