<template>
	<NcPicker v-if="linkTo && !locked" :model-value="modelValue || ''" :doctype="user ? '' : linkTo" :title-field="f.title_field || ''" :fetcher="user ? findUser : null" :filters="linkFilters" :search-fields="f.search || []" :title="title" :label="label" @update:model-value="$emit('update:modelValue', $event)" />
	<label v-else-if="f.fieldtype === 'Check'"><input type="checkbox" :checked="!!+modelValue" :disabled="locked" @change="$emit('update:modelValue', $event.target.checked ? 1 : 0)" /> {{ f.label }}</label>
	<div v-else-if="locked" class="fro" :class="{ full: isLong }"><b>{{ f.label }}</b>
		<a v-if="isFile && modelValue" :href="modelValue" target="_blank" rel="noopener">{{ __("Mở tệp") }}</a><a v-else-if="docHref" :href="docHref">{{ shown }}</a><span v-else class="pre">{{ shown }}</span></div>
	<label v-else :class="{ full: isLong }">{{ label }}
		<select v-if="f.fieldtype === 'Select'" :value="modelValue || ''" @change="$emit('update:modelValue', $event.target.value)"><option v-for="o in choices" :key="o" :value="o">{{ o ? optionLabel(o) : "—" }}</option></select>
		<textarea v-else-if="isLong" :value="modelValue || ''" :rows="f.fieldtype === 'Small Text' ? 2 : 6" @input="$emit('update:modelValue', $event.target.value)"></textarea>
		<input v-else-if="f.fieldtype === 'Date'" type="date" :value="modelValue || ''" @change="$emit('update:modelValue', $event.target.value)" />
		<template v-else-if="isFile"><input type="file" :disabled="uploading" @change="upload" />
			<small v-if="fileError" class="err" role="alert">{{ fileError }}</small><small v-else class="mut">{{ uploading ? __("Đang tải tệp lên…") : (modelValue ? __("Đang có: {0}", [String(modelValue).split("/").pop()]) : "") }}</small> <a v-if="modelValue && !uploading" :href="modelValue" target="_blank" rel="noopener">{{ __("Mở tệp") }}</a></template>
		<template v-else-if="isNum"><input type="text" inputmode="decimal" :value="modelValue == null ? '' : modelValue" @input="$emit('update:modelValue', $event.target.value)" />
			<small v-if="f.money && read(modelValue) >= 1000" class="mut">{{ dg(read(modelValue)) }}</small></template>
		<template v-else-if="f.fieldtype === 'Password'"><input type="password" autocomplete="new-password" :value="modelValue || ''" :disabled="modelValue === false" @input="$emit('update:modelValue', $event.target.value)" />
			<small class="mut">{{ modelValue === false ? __("Khóa đang lưu sẽ bị xóa khi lưu.") : f.has_value ? __("Đang có khóa. Để trống thì giữ nguyên.") : __("Chưa có khóa.") }}</small>
			<button v-if="f.has_value" type="button" class="b s" @click.prevent="$emit('update:modelValue', modelValue === false ? '' : false)">{{ modelValue === false ? __("Giữ khóa đang lưu") : __("Xóa khóa đang lưu") }}</button></template>
		<input v-else type="text" :value="modelValue || ''" @input="$emit('update:modelValue', $event.target.value)" />
		<small v-if="note" class="note i" role="status">{{ note }}</small>
		<small v-if="hint" class="mut">{{ hint }}</small>
	</label>
</template>

<script>
import { computed, ref } from "vue";
import NcPicker from "./NcPicker.vue";
import { call } from "../api.js";
import { check, isNumber, linkFilters, readNumber } from "../fields.js";
import { uploadPrivate } from "../upload.js";
import { optionLabel, ruleLabel } from "../names.js";
import { recordOf } from "../routes.js";
import { boMa, dg, ngay, ngayGio, nq } from "../format.js";
import { __ } from "../i18n.js";

const LONG = ["Small Text", "Long Text", "Text", "Code"];
// Một ô của NcForm, dựng theo kiểu trường của DocType (NORM-115 T14).
export default {
	name: "NcField",
	components: { NcPicker },
	props: {
		f: { type: Object, required: true },
		modelValue: { type: [String, Number, Boolean], default: "" },
		locked: Boolean,
		required: Boolean,
		title: { type: String, default: "" }, // tên của bản ghi liên kết đang chọn
		row: { type: Object, default: () => ({}) }, // bản ghi (hoặc dòng) chứa ô này: lọc ô chọn theo ô khác
		note: { type: String, default: "" }, // câu hiện theo giá trị đang chọn
		linkDoctype: { type: String, default: "" }, // DocType của trường Dynamic Link
	},
	emits: ["update:modelValue"],
	setup(props, { emit }) {
		const uploading = ref(false);
		const fileError = ref("");
		const linkTo = computed(() => (props.f.fieldtype === "Link" ? props.f.options : props.f.fieldtype === "Dynamic Link" ? props.linkDoctype : ""));
		return {
			uploading, fileError, linkTo, optionLabel: (v) => optionLabel(v, props.f.fieldname), dg, read: readNumber, __,
			user: computed(() => linkTo.value === "User"),
			findUser: async (txt) => (await call("normcore.api.nc_form.search_users", { txt })).map((u) => ({ name: u.name, title: u.full_name })),
			// Mã yêu cầu trong mô tả trường dành cho người làm phần mềm, không hiện cho người dùng.
			hint: computed(() => boMa(props.f.description)),
			label: computed(() => props.f.label + (props.required ? " *" : "")),
			choices: computed(() => {
				const [when, drop] = props.f.hide_options || [];
				const list = String(props.f.options || "").split("\n").map((x) => x.trim()).filter((x) => !(drop && drop.includes(x) && check(when, props.row)));
				return !props.modelValue && !list.includes("") ? ["", ...list] : list;
			}),
			// Văn bản pháp lý bấm mở được ngay tại chỗ đang trích (YC-14).
			docHref: computed(() => (linkTo.value === "NC Legal Document" && props.modelValue ? recordOf(linkTo.value, props.modelValue) : "")),
			linkFilters: computed(() => linkFilters(props.f, props.row)),
			isLong: computed(() => LONG.includes(props.f.fieldtype)),
			isFile: computed(() => ["Attach", "Attach Image"].includes(props.f.fieldtype)),
			isNum: computed(() => isNumber(props.f)),
			shown: computed(() => {
				const v = props.modelValue;
				if (props.f.fieldtype === "Password") return props.f.has_value ? __("Đang có khóa") : __("Chưa có khóa");
				if (v == null || v === "") return "—";
				if (props.title && props.title !== v) return ruleLabel(props.title) + " · " + v;
				if (props.f.fieldtype === "Date") return ngay(v);
				if (props.f.fieldtype === "Datetime") return ngayGio(v);
				if (props.f.fieldname === "fiscal_year") return String(v); // năm, không phải số đếm (YC-44)
				if (isNumber(props.f)) return props.f.money ? dg(readNumber(v)) : nq(readNumber(v));
				return props.f.fieldtype === "Select" ? optionLabel(v, props.f.fieldname) : LONG.includes(props.f.fieldtype) ? boMa(v) : ruleLabel(v);
			}),
			upload: async (e) => {
				const file = e.target.files[0];
				if (!file) return;
				uploading.value = true;
				fileError.value = "";
				try {
					emit("update:modelValue", await uploadPrivate(file));
				} catch (err) {
					fileError.value = err.message;
				} finally {
					uploading.value = false;
				}
			},
		};
	},
};
</script>
