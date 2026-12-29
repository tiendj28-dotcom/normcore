<template>
	<NcScreen :title="__('Kế hoạch chất lượng')" :sub="__('Số test nội kiểm và chuẩn máy ước tính mỗi năm, tính ở server.')" :state="state" :error="error" :read-only="readOnly" @retry="reload">
		<section class="card" style="flex:1 1 560px">
			<div class="tw">
				<table class="t">
					<thead><tr><th>{{ __("Hệ thống xét nghiệm") }}</th><th class="num">{{ __("Ngày chạy mỗi năm") }}</th><th class="num">{{ __("Test nội kiểm / năm") }}</th><th class="num">{{ __("Test chuẩn máy / năm") }}</th><th>{{ __("Ghi chú") }}</th><th></th></tr></thead>
					<tbody>
						<tr v-for="r in rows" :key="r.name">
							<td>{{ r.test_system }}</td><td class="num">{{ n0(r.run_days_per_year) }}</td>
							<td class="num">{{ r.est ? n0(r.est.iqc_tests) : "—" }}</td><td class="num">{{ r.est ? n0(r.est.calibration_tests) : "—" }}</td>
							<td><span v-if="r.est && !r.est.complete" class="tag w">{{ __("Chưa đủ dữ liệu") }}</span><span v-if="r.warn" class="tag e">{{ r.warn }}</span></td>
							<td><a class="b" :href="desk('nc-qc-plan', r.name)" target="_blank" rel="noopener">{{ readOnly ? __("Xem trên Desk") : __("Sửa trên Desk") }}</a></td>
						</tr>
						<tr v-if="!rows.length"><td colspan="6" class="mut">{{ __("Chưa có kế hoạch chất lượng nào.") }}</td></tr>
					</tbody>
				</table>
			</div>
		</section>
	</NcScreen>
</template>

<script>
import { computed } from "vue";
import NcScreen from "../../components/NcScreen.vue";
import { call, getDoc, getList } from "../../api.js";
import { useLoad } from "../../load.js";
import { n0 } from "../../format.js";
import { __ } from "../../i18n.js";
import { deskUrlFromSlug } from "../../desk.js";

// xn.cl (SCR-DSK-033): đọc NC QC Plan; số test ước tính từ qc_plan.estimate_tests và cảnh báo từ qc_plan.missing_iqc_warning (server tính).
export default {
	name: "XnQcPlan",
	components: { NcScreen },
	props: { readOnly: Boolean },
	setup() {
		const { state, data, error, reload } = useLoad(async () => {
			const plans = await getList("NC QC Plan", null, ["name", "test_system", "run_days_per_year"], { order_by: "modified desc" });
			return Promise.all(
				plans.map(async (p) => {
					try {
						const doc = await getDoc("NC QC Plan", p.name);
						const est = await call("normcore.api.qc_plan.estimate_tests", { plan: JSON.stringify(doc) });
						const w = await call("normcore.api.qc_plan.missing_iqc_warning", { test_system: p.test_system });
						return { ...p, est, warn: w.warning ? w.message : "" };
					} catch (e) {
						return { ...p, est: null, warn: e.message };
					}
				})
			);
		});
		return { state, error, reload, rows: computed(() => data.value || []), n0, desk: deskUrlFromSlug, __ };
	},
};
</script>
