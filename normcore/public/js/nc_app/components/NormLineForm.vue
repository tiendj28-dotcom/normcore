<template>
	<form class="form-grid" @submit.prevent="$emit('save', payload())">
		<label>{{ __("Thành phần") }} *
			<select v-model="f.component" :disabled="!!line" @change="f.resource = ''"><option v-for="c in options.component" :key="c" :value="c">{{ LABEL[c] || c }}</option></select></label>
		<NcPicker v-model="f.resource" :fetcher="find" :title="title" :label="__('Nguồn lực')" required />
		<label v-if="f.component === 'LABOR'">{{ __("Số người") }} <input v-model.number="f.headcount" type="number" min="1" step="1" /></label>
		<label>{{ __("Định mức bệnh viện") }} * <input v-model="f.hospital_qty" type="text" inputmode="decimal" /></label>
		<label>{{ __("Đơn vị") }} <input v-model="f.uom" type="text" /></label>
		<label v-if="material">{{ __("Hao hụt (%)") }} <input v-model="f.wastage_rate" type="text" inputmode="decimal" /></label>
		<label v-if="material && num(f.wastage_rate) > cap">{{ __("Lý do hao hụt vượt {0}%", [n2(cap)]) }} * <input v-model="f.wastage_reason" type="text" /></label>
		<label>{{ __("Căn cứ") }} <select v-model="f.basis"><option value="">—</option><option v-for="b in options.basis" :key="b" :value="b">{{ b }}</option></select></label>
		<label>{{ __("Ghi rõ căn cứ") }} <input v-model="f.basis_ref" type="text" /></label>
		<label>{{ __("Định mức cơ quan ban hành") }} <input v-model="f.authority_qty" type="text" inputmode="decimal" /></label>
		<label v-if="num(f.authority_qty) > 0">{{ __("Văn bản của định mức ban hành") }} <input v-model="f.authority_ref" type="text" /></label>
		<label v-if="paraclinical">{{ __("Mức tính chi phí") }} <select v-model="f.cost_level"><option v-for="o in options.cost_level" :key="o.value" :value="o.value">{{ o.label }}</option></select></label>
		<label v-if="paraclinical"><input v-model="f.apply_k" type="checkbox" :true-value="1" :false-value="0" /> {{ __("Nhân hệ số k") }}</label>
		<label><input v-model="f.is_excluded" type="checkbox" :true-value="1" :false-value="0" /> {{ __("Loại trừ, không tính vào giá") }}</label>
		<label v-if="f.is_excluded">{{ __("Lý do loại trừ") }} * <select v-model="f.exclude_reason"><option value="">—</option><option v-for="x in options.exclude_reason" :key="x" :value="x">{{ x }}</option></select></label>
		<p v-if="error" class="note e full" role="alert">{{ error }}</p>
		<div class="bs">
			<span v-if="missing" class="mut">{{ __("Còn thiếu: {0}", [missing]) }}</span>
			<button type="button" class="b" @click="$emit('cancel')">{{ __("Hủy") }}</button>
			<button type="submit" class="b p" :disabled="busy || !!missing">{{ line ? __("Lưu dòng") : __("Thêm dòng") }}</button>
		</div>
	</form>
</template>

<script>
import { computed, reactive } from "vue";
import NcPicker from "./NcPicker.vue";
import { call } from "../api.js";
import { n2, num } from "../format.js";
import { COMPONENT_LABEL } from "../names.js";
import { __ } from "../i18n.js";

const FIELDS = ["component", "resource", "headcount", "hospital_qty", "uom", "wastage_rate", "wastage_reason", "basis", "basis_ref", "authority_qty", "authority_ref", "is_excluded", "exclude_reason", "cost_level", "apply_k"];
const NUM = ["hospital_qty", "wastage_rate", "authority_qty"];
// Form thêm/sửa một dòng định mức trên /nc (NORM-115 T6). Mọi ràng buộc do norm.save_line kiểm; ở đây chỉ nhắc ô bắt buộc.
export default {
	name: "NormLineForm",
	components: { NcPicker },
	props: { normSet: String, line: { type: Object, default: null }, options: { type: Object, required: true }, cap: { type: Number, default: 0 }, paraclinical: Boolean, busy: Boolean, error: { type: String, default: "" } },
	emits: ["save", "cancel"],
	setup(props) {
		const src = props.line || { component: "LABOR", headcount: 1, cost_level: "RESULT" };
		const show = (v) => (v == null || v === "" ? "" : String(v).replace(".", ","));
		const f = reactive(Object.fromEntries(FIELDS.map((k) => [k, NUM.includes(k) ? show(src[k]) : src[k] ?? ""])));
		const missing = computed(() => [!f.resource && __("nguồn lực"), !(num(f.hospital_qty) > 0) && !f.is_excluded && __("định mức"), f.is_excluded && !f.exclude_reason && __("lý do loại trừ")].filter(Boolean).join(", "));
		return {
			f, missing, num, n2, __, LABEL: COMPONENT_LABEL,
			title: props.line ? String(props.line.resource_label || "").replace(props.line.resource + " — ", "") : "",
			material: computed(() => ["DRUG", "SUPPLY", "UTILITY"].includes(f.component)),
			find: async (txt) => (await call("normcore.api.norm.search_resources", { norm_set: props.normSet, component: f.component, txt })).map((o) => ({ name: o.value, title: o.label.replace(o.value + " — ", "") })),
			payload: () => {
				const out = { resource_doctype: props.options.resource_doctype_by_component[f.component] };
				FIELDS.forEach((k) => (out[k] = NUM.includes(k) ? num(f[k]) || 0 : f[k]));
				out.headcount = f.component === "LABOR" ? f.headcount || 1 : 0;
				if (!props.paraclinical) delete out.cost_level, delete out.apply_k;
				if (props.line) delete out.component;
				return out;
			},
		};
	},
};
</script>
