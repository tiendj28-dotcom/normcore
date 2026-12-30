<template>
	<details v-if="d.doc.norm_template && d.template_items.length" class="nc-mx" :open="d.template_items.some((t) => t.is_mandatory && !t.satisfied)">
		<summary>{{ __("Khoản mục của mẫu {0}", [d.doc.norm_template]) }}</summary>
		<div class="tw"><table class="t">
			<thead><tr><th>{{ __("Khoản mục") }}</th><th>{{ __("Thành phần") }}</th><th>{{ __("Mức tính mặc định") }}</th><th>{{ __("Bắt buộc") }}</th><th>{{ __("Tình trạng") }}</th><th></th></tr></thead>
			<tbody><tr v-for="t in d.template_items" :key="t.item_name">
				<td>{{ t.item_name }}</td><td>{{ LABEL[t.component] || t.component }}</td><td>{{ levelOf(t.default_cost_level) }}</td><td>{{ t.is_mandatory ? __("Có") : "—" }}</td>
				<td><span class="tag" :class="t.satisfied ? 'p' : 'w'">{{ t.satisfied ? __("Đã có") : __("Còn thiếu") }}</span></td>
				<td><button v-if="lineOf(t)" type="button" class="b s" @click="$emit('focus', lineOf(t).line_id)">{{ __("Tới dòng {0}", [lineOf(t).line_id]) }}</button></td></tr></tbody>
		</table></div>
	</details>
</template>

<script>
import { COMPONENT_LABEL } from "../../names.js";
import { __ } from "../../i18n.js";

// Khoản mục bắt buộc của mẫu định mức đã được đáp ứng chưa (FR-NORM-023); trạng thái do máy chủ xét.
export default {
	name: "NormTemplateItems",
	props: { d: { type: Object, required: true } },
	emits: ["focus"],
	setup(props) {
		return {
			LABEL: COMPONENT_LABEL, __,
			levelOf: (v) => (props.d.options.cost_level.find((x) => x.value === v) || {}).label || v || "—",
			lineOf: (t) => props.d.groups.flatMap((g) => g.lines).find((l) => l.template_item === t.item_name),
		};
	},
};
</script>
