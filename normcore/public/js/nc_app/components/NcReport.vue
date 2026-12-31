<template>
	<NcScreen :title="title" :sub="sub" :state="state" :error="error" :read-only="readOnly" @retry="reload">
		<section class="card" style="flex:1 1 560px">
			<div v-if="fromRun" class="tbar"><label>{{ __("Lần tính giá") }}<select v-model="run" @change="fill"><option value="">—</option><option v-for="r in runs" :key="r.name" :value="r.name">{{ r.title || r.name }} · {{ r.name }} · {{ r.status }}</option></select></label></div>
			<form v-if="fields.length" class="tbar" @submit.prevent="applied++">
				<template v-for="f in fields" :key="f[0]">
					<NcPicker v-if="f[3]" v-model="values[f[0]]" :filters="f[3].filters ? f[3].filters(values) : null" :doctype="f[3].doctype" :title-field="f[3].titleField || ''" :label="__(f[1])" />
					<label v-else-if="f[2] === 'select'">{{ __(f[1]) }} <select v-model="values[f[0]]"><option v-for="o in f[4]" :key="String(o[0])" :value="o[0]">{{ __(o[1]) }}</option></select></label>
					<label v-else>{{ __(f[1]) }} <input v-model="values[f[0]]" :type="f[2] || 'text'" /></label>
				</template>
				<button type="submit" class="b">{{ __("Xem") }}</button>
			</form>
			<p v-if="message.length" class="note"><template v-for="(m, i) in message" :key="i"><br v-if="i" />{{ m }}</template></p>
			<dl v-if="summary.length" class="nc-sum"><div v-for="s in summary" :key="s.label"><dt>{{ s.label }}</dt><dd>{{ s.text }}</dd></div></dl>
			<p v-if="nested"><button type="button" class="b s" @click="folded = !folded">{{ folded ? __("Hiện chi tiết từng dòng") : __("Chỉ hiện dòng tổng") }}</button></p>
			<div class="tw">
				<table class="t">
					<thead><tr><th v-for="c in cols" :key="c.fieldname" :class="c.num ? 'num' : ''">{{ c.label }}</th></tr></thead>
					<tbody>
						<tr v-for="(r, i) in folded ? rows.filter((x) => !x.indent) : rows" :key="i">
							<td v-for="(c, j) in cols" :key="c.fieldname" :class="c.num ? 'num' : ''" :style="nested && !j && r.indent ? 'padding-left:32px' : nested && !r.indent ? 'font-weight:600' : ''">{{ show(r[c.fieldname], c) }}</td>
						</tr>
						<tr v-if="!rows.length"><td :colspan="cols.length || 1" class="mut">{{ emptyText || (fromRun ? __("Không còn thiếu gì trong phạm vi đã chọn.") : __("Không có dữ liệu.")) }}</td></tr>
					</tbody>
				</table>
			</div>
			<slot name="extra" :values="values" />
			<p v-if="rows.length"><button type="button" class="b" :disabled="busy" @click="excel">{{ __("Tải Excel") }}</button> <span v-if="note" class="note e" role="alert">{{ note }}</span></p>
		</section>
	</NcScreen>
</template>

<script>
import { computed, reactive, ref } from "vue";
import NcScreen from "./NcScreen.vue";
import NcPicker from "./NcPicker.vue";
import { getList, runReport } from "../api.js";
import { LINKS, nameMap } from "../names.js";
import { useLoad, useWork } from "../load.js";
import { n0, ngay, nq } from "../format.js";
import { __ } from "../i18n.js";
import { download } from "../upload.js";

// Màn hình báo cáo chỉ đọc: frappe.desk.query_report.run; số liệu nguyên từ server, client chỉ định dạng.
const NUM = new Set(["Currency", "Float", "Int", "Percent"]);
const NAMED = new Set(["costing_run", "base_run", "compare_run"]); // lần tính: mã mới phân biệt được
export default {
	name: "NcReport",
	components: { NcScreen, NcPicker },
	props: {
		report: { type: String, required: true },
		title: String,
		sub: { type: String, default: "" },
		emptyText: { type: String, default: "" },
		fields: { type: Array, default: () => [] }, // [[khóa bộ lọc, nhãn, kiểu input hoặc "select", ô chọn liên kết { doctype, titleField }, lựa chọn [[giá trị, nhãn]]]]
		arg: { type: String, default: "" }, // lần tính mở sẵn, hoặc bộ lọc "khóa=giá trị&khóa=giá trị"
		readOnly: Boolean,
		fromRun: Boolean, // lấy bộ lọc từ một lần tính giá (NORM-115 G22)
		preset: { type: Object, default: () => ({}) }, // bộ lọc điền sẵn
	},
	setup(props) {
		const values = reactive({ ...props.preset, ...(props.arg.includes("=") ? Object.fromEntries(new URLSearchParams(props.arg)) : {}) });
		// Có chọn lần tính thì máy chủ lấy đúng phạm vi khoa, dịch vụ của lần tính đó (N3).
		const filters = () => Object.fromEntries(Object.entries({ ...values, ...(props.fromRun ? { costing_run: run.value } : {}) }).filter(([, v]) => v != null && v !== ""));
		const { busy, note, work } = useWork();
		const applied = ref(0);
		const names = ref({});
		const run = ref("");
		const runs = ref([]);
		const FROM = ["fiscal_year", "parameter_set", "price_category", "costing_date", "volume_scenario", "compliance_allocation_mode"];
		const fill = () => {
			const r = runs.value.find((x) => x.name === run.value);
			if (r) FROM.forEach((k) => (values[k] = r[k]));
			applied.value++;
		};
		const { state, data, error, reload } = useLoad(async () => {
			if (props.fromRun && !runs.value.length) {
				runs.value = await getList("NC Costing Run", { based_on_run: ["is", "not set"] }, ["name", "title", "status", ...FROM], { order_by: "creation desc", limit_page_length: 0 }).catch((e) => {
					// Vai không đọc được lần tính (Trưởng khoa) vẫn chạy được báo cáo với bộ lọc tự chọn, như Desk.
					if (e.kind === "perm") return [];
					throw e;
				});
				// Lần tính mở sẵn có thể là lần tính lại (based_on_run) nên không nằm trong danh sách trên.
				if (props.arg && !props.arg.includes("=") && !runs.value.some((r) => r.name === props.arg)) runs.value = [...(await getList("NC Costing Run", { name: props.arg }, ["name", "title", "status", ...FROM]).catch(() => [])), ...runs.value];
				const pick = runs.value.find((r) => r.name === props.arg) || runs.value[0];
				run.value = pick ? pick.name : "";
				if (pick) FROM.forEach((k) => (values[k] = pick[k]));
			}
			const out = await runReport(props.report, filters());
			// Cột liên kết chỉ có mã thì hiện tên (C1); báo cáo đã có cột tên riêng thì giữ nguyên.
			const byType = Object.fromEntries(Object.values(LINKS));
			const links = (out.columns || []).filter((c) => c.fieldtype === "Link" && byType[c.options] && !NAMED.has(c.fieldname));
			const maps = await Promise.all(links.map((c) => nameMap(c.options, byType[c.options], (out.result || []).map((r) => r && r[c.fieldname]))));
			names.value = Object.fromEntries(links.map((c, i) => [c.fieldname, maps[i]]));
			return out;
		}, [applied]);
		const cols = computed(() =>
			((data.value && data.value.columns) || []).map((c) =>
				typeof c === "string" ? { fieldname: c, label: c } : { ...c, num: NUM.has(c.fieldtype) }
			)
		);
		const rows = computed(() => ((data.value && data.value.result) || []).filter((r) => r && !Array.isArray(r)));
		const show = (v, c) => {
			if (v == null || v === "") return "";
			if ((names.value[c.fieldname] || {})[v]) return names.value[c.fieldname][v];
			if (c.fieldtype === "Currency") return n0(v);
			if (c.fieldtype === "Float" || c.fieldtype === "Percent") return nq(Math.round(v * 1e4) / 1e4);
			if (c.fieldtype === "Date") return ngay(v);
			return v;
		};
		// Tệp do Frappe dựng, cùng quyền xuất với báo cáo gốc.
		const excel = () => work(() => download("frappe.desk.query_report.export_query", { report_name: props.report, file_format_type: "Excel", filters: JSON.stringify(filters()), visible_idx: JSON.stringify(data.value.result.map((_, i) => i)) }));
		const folded = ref(false);
		const plain = (html) => String(html || "").replace(/<(br|li|p|div|ul)[^>]*>/gi, "\n").replace(/<[^>]+>/g, "").replace(/&lt;/g, "<").replace(/&gt;/g, ">").replace(/&quot;/g, '"').replace(/&#39;/g, "'").replace(/&amp;/g, "&").split("\n").map((x) => x.trim()).filter(Boolean);
		return {
			folded,
			nested: computed(() => rows.value.some((r) => r.indent)),
			summary: computed(() => ((data.value && data.value.report_summary) || []).filter((s) => s && s.label).map((s) => ({ label: s.label, text: s.datatype === "Currency" ? n0(s.value) : s.datatype === "Date" ? ngay(s.value) : NUM.has(s.datatype) || typeof s.value === "number" ? nq(s.value) : s.value }))),
			run, runs, fill, values, applied, state, error, reload, cols, rows, show, busy, note, excel, message: computed(() => plain(data.value && data.value.message)), __,
		};
	},
};
</script>
