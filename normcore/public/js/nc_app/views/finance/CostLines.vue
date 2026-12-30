<template>
	<div class="tw"><table class="t">
		<thead><tr><th>{{ __("Nguồn lực") }}</th><th class="num">{{ __("Lượng") }}</th><th class="num">{{ __("Đơn giá") }}</th><th class="num">{{ __("Số tiền") }}</th><th>{{ __("Nguồn đơn giá") }}</th></tr></thead>
		<tbody><tr v-for="(l, i) in lines" :key="i" :class="{ wa: l.warning }">
			<td>{{ l.resource_label || l.component }} <small class="mut">{{ l.norm_line_id }}</small><small v-if="l.cost_level_label" class="mut"> · {{ l.cost_level_label }}</small></td>
			<td class="num">{{ n2(l.applied_qty) }}<small v-if="l.divisor_value" class="mut"> ÷ {{ n2(l.divisor_value) }} {{ l.divisor_label }}</small></td>
			<td class="num">{{ n2(l.unit_rate) }}</td><td class="num">{{ dg(l.amount) }}</td>
			<td>{{ l.rate_source || "—" }}<p v-if="l.warning" class="mut">{{ l.warning }}</p></td>
		</tr></tbody>
	</table></div>
</template>

<script>
import { dg, n2 } from "../../format.js";
import { __ } from "../../i18n.js";

// Dòng chi phí của bảng giải trình (SCR-DSK-023): số nguyên từ API, mỗi dòng nêu mã dòng định mức và nguồn đơn giá.
export default { name: "CostLines", props: { lines: { type: Array, required: true } }, setup: () => ({ dg, n2, __ }) };
</script>
