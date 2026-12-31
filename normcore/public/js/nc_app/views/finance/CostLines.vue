<template>
	<div class="tw"><table class="t">
		<thead><tr><th v-if="hasPart">{{ __("Thành phần") }}</th><th>{{ __("Nguồn lực") }}</th><th>{{ __("Dòng định mức") }}</th><th class="num">{{ __("Lượng") }}</th><th v-if="hasK" class="num">{{ __("Hệ số k") }}</th><th class="num">{{ __("Đơn giá") }}</th><th class="num">{{ __("Số tiền") }}</th><th>{{ __("Nguồn") }}</th></tr></thead>
		<tbody><tr v-for="(l, i) in lines" :key="i" :class="{ wa: l.warning }">
			<td v-if="hasPart">{{ l.component_label }}</td><td>{{ l.resource_label || l.component }}<small v-if="l.cost_level_label" class="mut"> · {{ l.cost_level_label }}</small><small v-if="l.allowance" class="mut"><br />{{ chiTiet(l.allowance) }}</small></td>
			<td>{{ lineName(l.norm_line_id) }}<small v-if="lineName(l.norm_line_id) !== l.norm_line_id" class="mut"> {{ l.norm_line_id }}</small></td>
			<td class="num"><template v-if="l.headcount">{{ __("{0} người", [nq(l.headcount)]) }} × </template>{{ nq(l.applied_qty) }}{{ l.qty_unit ? " " + l.qty_unit : "" }}<small v-if="l.divisor_value" class="mut"> ÷ {{ nq(l.divisor_value) }} {{ l.divisor_label }}<template v-if="l.divisor_source"> ({{ l.divisor_source }})</template></small></td>
			<td v-if="hasK" class="num">{{ nk(l.k_factor) }}</td>
			<td class="num">{{ nq(l.unit_rate) }}{{ l.rate_unit ? " " + l.rate_unit : "" }}</td><td class="num">{{ dg(l.amount) }}</td>
			<td>{{ l.rate_source || "—" }}<small v-if="l.line_origin" class="mut"> · {{ l.line_origin }}</small><p v-if="l.warning" class="mut">{{ boMa(l.warning) }}</p></td>
		</tr></tbody>
	</table></div>
</template>

<script>
import { computed } from "vue";
import { boMa, dg, nk, nq } from "../../format.js";
import { __ } from "../../i18n.js";

// Dòng do máy chủ sinh cho xét nghiệm (không có trong bộ định mức) mang mã cố định; đọc thành tên.
const AUTO = [[/^EQ-P$/, "Linh kiện theo kết quả"], [/^EQ-E$/, "Điện của thiết bị"], [/^EQA$/, "Ngoại kiểm"], [/^QC-N\d*$/, "Vật liệu nội kiểm"], [/^QC-C\d*$/, "Chất chuẩn"]];
const lineName = (id) => {
	const hit = AUTO.find(([re]) => re.test(id || ""));
	return hit ? __(hit[1]) : id || "—";
};
// FR-COST-040: dòng Phụ cấp theo ca nêu đủ loại, vai trò, số người, mức nhà nước, tiền trước khi trừ, phần ngân sách nhà nước.
const chiTiet = (a) => __("{0}, vai trò {1}: {2} người × {3}, mức nhà nước {4}; trước khi trừ {5}, ngân sách nhà nước bảo đảm {6}, tính vào giá {7}", [a.class_label, a.role_label, nq(a.people), dg(a.rate), dg(a.state_rate), dg(a.gross_amount), dg(a.state_funded_amount), dg(a.amount)]);
// Dòng chi phí của bảng giải trình (SCR-DSK-023): số nguyên từ API, mỗi dòng nêu mã dòng định mức và nguồn đơn giá.
export default {
	name: "CostLines",
	props: { lines: { type: Array, required: true } },
	setup: (props) => ({ hasK: computed(() => props.lines.some((l) => l.k_factor)), hasPart: computed(() => props.lines.some((l) => l.component_label)), chiTiet, boMa, lineName, dg, nk, nq, __ }),
};
</script>
