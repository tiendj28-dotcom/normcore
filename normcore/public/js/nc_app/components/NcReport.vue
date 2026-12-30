<template>
	<NcScreen :title="title" :sub="sub" :state="state" :error="error" :read-only="!writable" @retry="reload">
		<section class="card" style="flex:1 1 560px">
			<form v-if="fields.length" class="seg" @submit.prevent="applied++">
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
						<tr v-if="!rows.length"><td :colspan="cols.length || 1" class="mut">{{ emptyText || __("Không có dữ liệu.") }}</td></tr>
					</tbody>
				</table>
			</div>
			<slot name="extra" />
			<p class="mut sm"><a :href="deskUrl" target="_blank" rel="noopener">{{ __("Mở báo cáo trên Desk") }}</a></p>
		</section>
	</NcScreen>
</template>

<script>
import { computed, reactive, ref } from "vue";
import NcScreen from "./NcScreen.vue";
import NcPicker from "./NcPicker.vue";
import { runReport } from "../api.js";
import { useLoad } from "../load.js";
import { n0, n2, ngay } from "../format.js";
import { __ } from "../i18n.js";
import { deskUrlFromSlug } from "../desk.js";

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
		writable: { type: Boolean, default: false }, // màn hình có khối ghi riêng (slot extra): không gắn nhãn Chỉ đọc
	},
	setup(props) {
		const values = reactive({});
		const applied = ref(0);
		const { state, data, error, reload } = useLoad(() => {
			const filters = {};
			Object.keys(values).forEach((k) => values[k] && (filters[k] = values[k]));
			return runReport(props.report, filters);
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
		const deskUrl = deskUrlFromSlug("query-report", props.report);
		return { values, applied, state, error, reload, cols, rows, show, deskUrl, message: computed(() => (data.value && data.value.message) || ""), __ };
	},
};
</script>
