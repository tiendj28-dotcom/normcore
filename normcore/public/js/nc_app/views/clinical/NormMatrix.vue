<template>
	<details class="nc-mx">
		<summary>{{ __("Chi phí tạm tính theo bước và cấu phần") }}</summary>
		<p class="mut">{{ d.summary.parameter_set ? __("Theo bộ tham số {0}.", [d.summary.parameter_set]) + " " : "" }}{{ __("Chỉ để tham khảo; giá thành chính thức tính ở lần tính giá.") }}</p>
		<p v-if="missing.length" class="note w">{{ __("Chưa đủ: các dòng sau thiếu đơn giá hoặc chưa liên kết danh mục.") }}
			<span class="acts"><button v-for="l in missing" :key="l.line_id" type="button" class="b s" @click="$emit('focus', l.line_id)">{{ l.line_id }} · {{ nameOf(l) }}</button></span></p>
		<div class="tw"><table class="t">
			<thead><tr><th>{{ __("Bước") }}</th><th v-for="c in d.options.component" :key="c" class="num">{{ LABEL[c] || c }}</th><th class="num">{{ __("Tổng") }}</th></tr></thead>
			<tbody>
				<tr v-for="(comps, key) in d.summary.by_step_component" :key="key"><td>{{ stepName(key) }}</td><td v-for="c in d.options.component" :key="c" class="num">{{ money(comps[c]) }}</td><td class="num">{{ money(totalOf(key)) }}</td></tr>
				<tr><td><b>{{ __("Tổng") }}</b></td><td v-for="c in d.options.component" :key="c" class="num"><b>{{ money(d.summary.by_component[c]) }}</b></td><td class="num"><b>{{ dg(d.summary.total) }}</b></td></tr>
			</tbody>
		</table></div>
	</details>
</template>

<script>
import { computed } from "vue";
import { COMPONENT_LABEL } from "../../names.js";
import { dg } from "../../format.js";
import { __ } from "../../i18n.js";

// Bảng bước × cấu phần (SCR-DSK-014): mọi số lấy nguyên từ norm.get_norm_set, không cộng ở client.
export default {
	name: "NormMatrix",
	props: { d: { type: Object, required: true } },
	emits: ["focus"],
	setup(props) {
		const step = (key) => props.d.steps.find((s) => s.step_id === key);
		return {
			LABEL: COMPONENT_LABEL, dg, __,
			money: (v) => (Number(v) ? dg(v) : "–"),
			nameOf: (l) => String(l.resource_label || "").replace(l.resource + " — ", "") || __("Chưa liên kết danh mục"),
			missing: computed(() => props.d.groups.flatMap((g) => g.lines).filter((l) => !l.excluded && (l.no_price || l.unlinked))),
			stepName: (key) => (key === "service" ? __("Chung cho cả dịch vụ") : step(key) ? step(key).step_title + " · " + key : __("{0} (đã bỏ)", [key])),
			totalOf: (key) => {
				const g = key === "service" ? props.d.groups[props.d.groups.length - 1] : props.d.groups.find((x) => x.step_id === key);
				return g ? g.total : null;
			},
		};
	},
};
</script>
