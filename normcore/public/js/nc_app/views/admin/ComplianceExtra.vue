<template>
	<section v-if="days !== null || live" class="card" style="flex:1 1 320px">
		<h2>{{ __("Thời hạn") }}</h2>
		<p v-if="days !== null"><span class="tag" :class="days < 0 ? 'e' : doc.status === 'Sắp hết hạn' ? 'w' : 'p'">{{ doc.status || "—" }}</span> {{ days >= 0 ? __("Còn {0} ngày là hết hạn.", [days]) : __("Đã quá hạn {0} ngày.", [-days]) }}</p>
		<p v-if="live" class="mut">{{ __("Nhập ngày thực hiện và chu kỳ thì ngày hết hạn được gợi ý khi còn trống; sửa được.") }}</p>
	</section>
</template>

<script>
import { computed, watch } from "vue";
import { readNumber } from "../../fields.js";
import { __ } from "../../i18n.js";

const day = (s) => (/^\d{4}-\d{2}-\d{2}/.test(s || "") ? Date.UTC(+s.slice(0, 4), +s.slice(5, 7) - 1, +s.slice(8, 10)) : NaN);
// Cộng tháng, ngày 31 lùi về ngày cuối tháng (như frappe.datetime.add_months).
function addMonths(s, months) {
	const [y, m, d] = s.slice(0, 10).split("-").map(Number);
	const last = new Date(Date.UTC(y, m - 1 + months + 1, 0)).getUTCDate();
	return new Date(Date.UTC(y, m - 1 + months, Math.min(d, last))).toISOString().slice(0, 10);
}
// Dưới form hồ sơ tuân thủ (SCR-DSK-035, ASM-102): số ngày còn lại, gợi ý ngày hết hạn.
export default {
	name: "ComplianceExtra",
	onNew: true, // hiện cả khi bản ghi chưa lưu
	props: { name: { type: String, default: "" }, doc: { type: Object, default: () => ({}) }, readOnly: Boolean, live: { type: Object, default: null }, version: { type: String, default: "" } },
	setup(props) {
		watch(
			() => props.live && [props.live.performed_on, props.live.cycle_months],
			() => {
				const x = props.live;
				const months = x ? readNumber(x.cycle_months) : NaN;
				if (!x || props.readOnly || x.expiry_date || isNaN(day(x.performed_on)) || !(months > 0)) return;
				x.expiry_date = addMonths(x.performed_on, Math.round(months));
			}
		);
		return {
			days: computed(() => {
				const now = new Date();
				const n = props.name ? Math.round((day(props.doc.expiry_date) - Date.UTC(now.getFullYear(), now.getMonth(), now.getDate())) / 86400000) : NaN;
				return isNaN(n) ? null : n;
			}),
			__,
		};
	},
};
</script>
