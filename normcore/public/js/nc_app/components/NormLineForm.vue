<template>
	<form v-if="caseLine" class="form-grid" @submit.prevent="$emit('save', payload())" @keydown.enter="enterNext">
		<p class="full"><b>{{ __("Phụ cấp phẫu thuật, thủ thuật · {0}", [__(ROLE[line.allowance_role])]) }}</b></p>
		<label>{{ __("Số người mỗi ca") }} * <input v-model="f.hospital_qty" type="text" inputmode="numeric" /></label>
		<label>{{ __("Số người tối đa") }} <input v-model="f.authority_qty" type="text" inputmode="numeric" /><small class="mut">{{ __("Theo văn bản quy định. Khai nhiều hơn thì tính theo số tối đa.") }}</small></label>
		<label v-if="num(f.authority_qty) > 0">{{ __("Văn bản quy định số người") }} <input v-model="f.authority_ref" type="text" /></label>
		<label>{{ __("Căn cứ") }} * <select v-model="f.basis"><option value="">—</option><option v-for="b in options.basis" :key="b" :value="b">{{ b }}</option></select></label>
		<label>{{ __("Ghi rõ căn cứ") }} <input v-model="f.basis_ref" type="text" /></label>
		<label><input v-model="f.is_excluded" type="checkbox" :true-value="1" :false-value="0" /> {{ __("Loại trừ, không tính vào giá") }}</label>
		<label v-if="f.is_excluded">{{ __("Lý do loại trừ") }} * <select v-model="f.exclude_reason"><option value="">—</option><option v-for="x in options.exclude_reason" :key="x" :value="x">{{ x }}</option></select></label>
		<p v-if="error" class="note e full" role="alert">{{ error }}</p>
		<div class="bs">
			<span v-if="missing" class="mut">{{ __("Còn thiếu: {0}", [missing]) }}</span>
			<button type="button" class="b" @click="$emit('cancel')">{{ __("Hủy") }}</button>
			<button type="submit" class="b p" :disabled="busy || !!missing">{{ __("Lưu dòng") }}</button>
		</div>
	</form>
	<form v-else class="form-grid" @submit.prevent="$emit('save', payload())" @keydown.enter="enterNext">
		<label>{{ __("Thành phần") }} *
			<select v-model="f.component" @change="onComponent"><option v-for="c in options.component" :key="c" :value="c">{{ LABEL[c] || c }}</option></select></label>
		<NcPicker v-model="f.resource" :fetcher="find" :title="title" :label="__('Nguồn lực')" required />
		<label v-if="f.component === 'LABOR'">{{ __("Số người") }} <input v-model.number="f.headcount" type="number" min="1" step="1" /></label>
		<label>{{ __("Định mức bệnh viện") }} * <input v-model="f.hospital_qty" type="text" inputmode="decimal" /></label>
		<label>{{ __("Đơn vị") }} * <input v-model="f.uom" type="text" /></label>
		<label v-if="material">{{ __("Hao hụt (%)") }} <input v-model="f.wastage_rate" type="text" inputmode="decimal" :disabled="kOn" /><small v-if="kOn">{{ __("Hao hụt đã nằm trong hệ số k.") }}</small></label>
		<label v-if="material && num(f.wastage_rate) > cap">{{ __("Lý do hao hụt vượt {0}%", [n2(cap)]) }} * <input v-model="f.wastage_reason" type="text" /></label>
		<label>{{ __("Căn cứ") }} * <select v-model="f.basis"><option value="">—</option><option v-for="b in options.basis" :key="b" :value="b">{{ b }}</option></select></label>
		<label>{{ __("Ghi rõ căn cứ") }} <input v-model="f.basis_ref" type="text" /></label>
		<label>{{ __("Định mức cơ quan ban hành") }} <input v-model="f.authority_qty" type="text" inputmode="decimal" /></label>
		<label v-if="num(f.authority_qty) > 0">{{ __("Văn bản của định mức ban hành") }} <input v-model="f.authority_ref" type="text" /></label>
		<label v-if="paraclinical">{{ __("Mức tính chi phí") }} <select v-model="f.cost_level"><option v-for="o in options.cost_level" :key="o.value" :value="o.value">{{ o.label }}</option></select></label>
		<label v-if="attachable">{{ __("Gắn với") }} * <select v-model="f.attach_to"><option value="">—</option><option v-for="a in attachChoices" :key="a" :value="a">{{ a }}</option></select></label>
		<NcPicker v-if="attachable && f.attach_to === 'Thiết bị'" v-model="f.attach_equipment" :fetcher="findEquipment" :title="f.attach_equipment" :label="__('Thiết bị gắn với')" required />
		<label v-if="paraclinical && kAllowed"><input v-model="f.apply_k" type="checkbox" :true-value="1" :false-value="0" /> {{ __("Nhân hệ số k") }}</label>
		<label v-if="templateItems.length">{{ __("Khoản mục của mẫu") }} <select v-model="f.template_item"><option value="">—</option><option v-for="t in templateItems" :key="t.item_name" :value="t.item_name">{{ t.item_name }}</option></select></label>
		<label><input v-model="f.is_excluded" type="checkbox" :true-value="1" :false-value="0" /> {{ __("Loại trừ, không tính vào giá") }}</label>
		<label v-if="f.is_excluded">{{ __("Lý do loại trừ") }} * <select v-model="f.exclude_reason"><option value="">—</option><option v-for="x in options.exclude_reason" :key="x" :value="x">{{ x }}</option></select></label>
		<p v-if="error" class="note e full" role="alert">{{ error }}</p>
		<div class="bs">
			<span class="mut">{{ __("Enter sang ô kế tiếp, Ctrl+Enter để lưu.") }}</span>
			<span v-if="missing" class="mut">{{ __("Còn thiếu: {0}", [missing]) }}</span>
			<button type="button" class="b" @click="$emit('cancel')">{{ __("Hủy") }}</button>
			<button type="submit" class="b p" :disabled="busy || !!missing">{{ line ? __("Lưu dòng") : __("Thêm dòng") }}</button>
		</div>
	</form>
</template>

<script>
import { computed, reactive, watch } from "vue";
import NcPicker from "./NcPicker.vue";
import { call } from "../api.js";
import { n2, num } from "../format.js";
import { ROLE, perCase } from "../allowance.js";
import { COMPONENT_LABEL } from "../names.js";
import { enterNext } from "../enter.js";
import { __ } from "../i18n.js";

const FIELDS = ["component", "resource", "headcount", "hospital_qty", "uom", "wastage_rate", "wastage_reason", "basis", "basis_ref", "authority_qty", "authority_ref", "is_excluded", "exclude_reason", "cost_level", "apply_k", "attach_to", "attach_equipment", "template_item"];
const MINUTE = "phút";
const NUM = ["hospital_qty", "wastage_rate", "authority_qty"];
// Form thêm/sửa một dòng định mức trên /nc (NORM-115 T6). Mọi ràng buộc do norm.save_line kiểm; ở đây chỉ nhắc ô bắt buộc.
export default {
	name: "NormLineForm",
	components: { NcPicker },
	props: { normSet: String, line: { type: Object, default: null }, options: { type: Object, required: true }, cap: { type: Number, default: 0 }, paraclinical: Boolean, hasSystem: Boolean, templateItems: { type: Array, default: () => [] }, busy: Boolean, error: { type: String, default: "" } },
	emits: ["save", "cancel"],
	setup(props) {
		const src = props.line || { component: "LABOR", headcount: 1, uom: MINUTE, cost_level: "RESULT", basis: (props.options.basis || []).includes("Ước tính") ? "Ước tính" : "" };
		const show = (v) => (v == null || v === "" ? "" : String(v).replace(".", ","));
		const f = reactive(Object.fromEntries(FIELDS.map((k) => [k, NUM.includes(k) ? show(src[k]) : src[k] ?? ""])));
		// Dòng theo ngày-máy, theo kỳ phải gắn với hệ thống hoặc một thiết bị (ASM-034-09); k chỉ cho dòng theo kết quả (DI-17).
		const attachable = computed(() => props.paraclinical && ["DAY", "PERIOD"].includes(f.cost_level));
		const kAllowed = computed(() => props.hasSystem && f.cost_level === "RESULT" && ["DRUG", "SUPPLY"].includes(f.component));
		const kOn = computed(() => props.paraclinical && kAllowed.value && !!+f.apply_k);
		const attachChoices = computed(() => (props.options.attach_to || []).filter((a) => props.hasSystem || a !== "Hệ thống xét nghiệm"));
		watch(attachable, (on) => on && !f.attach_to && props.hasSystem && (f.attach_to = "Hệ thống xét nghiệm"));
		const material = computed(() => ["DRUG", "SUPPLY", "UTILITY"].includes(f.component));
		// Dòng Phụ cấp theo ca: chỉ nhập số người; thời gian, nguồn lực không dùng (FR-NORM-026).
		const caseLine = perCase(props.line);
		const people = (v) => /^\d+$/.test(String(v).trim()) && +v > 0;
		const missing = computed(() => caseLine ? [!f.is_excluded && !people(f.hospital_qty) && __("số người (số nguyên)"), f.authority_qty && num(f.authority_qty) > 0 && !people(f.authority_qty) && __("số người tối đa (số nguyên)"), !f.basis && __("căn cứ"), f.is_excluded && !f.exclude_reason && __("lý do loại trừ")].filter(Boolean).join(", ") : [!f.resource && __("nguồn lực"), !(num(f.hospital_qty) > 0) && !f.is_excluded && __("định mức"), !String(f.uom || "").trim() && __("đơn vị"), !f.basis && __("căn cứ"), material.value && num(f.wastage_rate) > props.cap && !String(f.wastage_reason || "").trim() && __("lý do hao hụt"), f.is_excluded && !f.exclude_reason && __("lý do loại trừ"), attachable.value && !f.attach_to && __("gắn với"), attachable.value && f.attach_to === "Thiết bị" && !f.attach_equipment && __("thiết bị gắn với")].filter(Boolean).join(", "));
		return {
			caseLine, ROLE, enterNext, f, missing, attachable, attachChoices, kAllowed, kOn, num, n2, __, LABEL: COMPONENT_LABEL,
			title: props.line ? String(props.line.resource_label || "").replace(props.line.resource + " — ", "") : "",
			material,
			// Nhân công tính theo phút: điền sẵn, đổi sang thành phần khác thì bỏ (N12).
			onComponent: () => {
				f.resource = "";
				if (f.component === "LABOR") f.uom = f.uom || MINUTE;
				else if (f.uom === MINUTE) f.uom = "";
			},
			find: async (txt) => (await call("normcore.api.norm.search_resources", { norm_set: props.normSet, component: f.component, txt })).map((o) => ({ name: o.value, title: o.label.replace(o.value + " — ", "") })),
			findEquipment: async (txt) => (await call("normcore.api.norm.search_resources", { norm_set: props.normSet, component: "EQUIPMENT", txt })).map((o) => ({ name: o.value, title: o.label.replace(o.value + " — ", "") })),
			payload: () => {
				if (caseLine) return { hospital_qty: num(f.hospital_qty) || 0, authority_qty: num(f.authority_qty) || 0, authority_ref: f.authority_ref, basis: f.basis, basis_ref: f.basis_ref, is_excluded: f.is_excluded, exclude_reason: f.exclude_reason };
				const out = { resource_doctype: props.options.resource_doctype_by_component[f.component] };
				FIELDS.forEach((k) => (out[k] = NUM.includes(k) ? num(f[k]) || 0 : f[k]));
				out.headcount = f.component === "LABOR" ? f.headcount || 1 : 0;
				if (!props.paraclinical) for (const k of ["cost_level", "apply_k", "attach_to", "attach_equipment"]) delete out[k];
				else {
					if (!kAllowed.value) out.apply_k = 0;
					out.attach_to = attachable.value ? f.attach_to || null : null;
					out.attach_equipment = out.attach_to === "Thiết bị" ? f.attach_equipment || null : null;
				}
				if (props.templateItems.length) out.template_item = f.template_item || null;
				else delete out.template_item;
				return out;
			},
		};
	},
};
</script>
