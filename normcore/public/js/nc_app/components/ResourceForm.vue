<template>
	<form class="form-grid" @submit.prevent="$emit('save', payload())">
		<label>{{ __("Loại") }} *<select v-model="f.resource_type" :disabled="!!row"><option v-for="t in TYPES" :key="t" :value="t">{{ __(t) }}</option></select></label>
		<NcPicker v-if="labor" v-model="f.linked_name" :fetcher="find" :title="row ? row.resource_text : ''" :label="__('Chức danh trong danh mục')" @picked="f.resource_text = $event.title" />
		<label>{{ __("Tên nguồn lực") }} *<input v-model="f.resource_text" type="text" /></label>
		<label v-if="labor">{{ __("Số người") }}<input v-model.number="f.headcount" type="number" min="1" /></label>
		<label>{{ labor ? __("Số phút") : __("Số lượng") }} *<input v-model="f.quantity" type="text" inputmode="decimal" /></label>
		<label v-if="!labor">{{ __("Đơn vị") }} *<input v-model="f.uom" type="text" /></label>
		<div class="bs">
			<span v-if="missing" class="mut">{{ __("Còn thiếu: {0}", [missing]) }}</span>
			<button type="button" class="b" @click="$emit('cancel')">{{ __("Hủy") }}</button>
			<button type="submit" class="b p" :disabled="busy || !!missing">{{ row ? __("Lưu nguồn lực") : __("Thêm") }}</button>
		</div>
	</form>
</template>

<script>
import { computed, reactive } from "vue";
import NcPicker from "./NcPicker.vue";
import { call } from "../api.js";
import { num } from "../format.js";
import { __ } from "../i18n.js";

const TYPES = ["Nhân lực", "Thuốc", "Hóa chất", "Dịch truyền", "Vật tư", "Thiết bị", "Phòng", "Khác"];
export default {
	name: "ResourceForm",
	components: { NcPicker },
	props: { row: { type: Object, default: null }, busy: Boolean },
	emits: ["save", "cancel"],
	setup(props) {
		const r = props.row || {};
		const f = reactive({ resource_type: r.resource_type || TYPES[0], linked_name: r.linked_name || "", resource_text: r.resource_text || "", headcount: r.headcount || 1, quantity: r.quantity == null ? "" : String(r.quantity).replace(".", ","), uom: r.uom || "" });
		const labor = computed(() => f.resource_type === "Nhân lực");
		return {
			f, labor, TYPES, __,
			missing: computed(() => [!f.resource_text.trim() && __("tên"), !(num(f.quantity) > 0) && (labor.value ? __("số phút") : __("số lượng")), !labor.value && !f.uom.trim() && __("đơn vị")].filter(Boolean).join(", ")),
			find: async (text) => (await call("normcore.api.procedure.suggest_catalog", { resource_type: f.resource_type, text })).map((o) => ({ name: o.name, title: o.label })),
			payload: () => ({ resource_type: f.resource_type, resource_text: f.resource_text.trim(), quantity: num(f.quantity), uom: labor.value ? null : f.uom.trim(), headcount: labor.value ? f.headcount || 1 : null, linked_name: labor.value ? f.linked_name : null }),
		};
	},
};
</script>
