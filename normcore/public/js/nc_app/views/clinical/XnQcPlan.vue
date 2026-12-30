<template>
	<NcForm v-if="arg" doctype="NC QC Plan" :name="arg.startsWith('+') ? '' : arg" :preset="preset" :can-create="!readOnly" :label="__('kế hoạch chất lượng')" back="#xn.cl" :open="link" :after="QcExtra" :read-only="readOnly" />
	<NcScreen v-else :title="__('Kế hoạch chất lượng')" :sub="__('Số xét nghiệm nội kiểm và chuẩn máy ước tính mỗi năm.')" :state="state" :error="error" :read-only="readOnly" @retry="reload">
		<section class="card" style="flex:1 1 560px">
			<div v-if="!readOnly" class="bs"><a class="b p" href="#xn.cl/+">{{ __("Thêm kế hoạch chất lượng") }}</a></div>
			<div class="tw">
				<table class="t">
					<thead><tr><th>{{ __("Hệ thống xét nghiệm") }}</th><th class="num">{{ __("Ngày chạy mỗi năm") }}</th><th class="num">{{ __("Nội kiểm mỗi năm") }}</th><th class="num">{{ __("Chuẩn máy mỗi năm") }}</th><th>{{ __("Ghi chú") }}</th><th></th></tr></thead>
					<tbody>
						<tr v-for="r in rows" :key="r.name">
							<td><NcName :name="r.service_name" :code="r.test_system" /></td><td class="num">{{ n0(r.run_days_per_year) }}</td>
							<td class="num">{{ n0(r.iqc_tests) }}</td><td class="num">{{ n0(r.calibration_tests) }}</td>
							<td><span v-if="!r.complete" class="tag w">{{ __("Chưa đủ dữ liệu") }}</span> <span v-if="r.warning" class="tag e">{{ r.warning }}</span><template v-if="r.complete && !r.warning">—</template></td>
							<td><a class="b s" :href="link(r.name)">{{ readOnly ? __("Xem") : __("Mở") }}</a></td>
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
import NcForm from "../../components/NcForm.vue";
import NcName from "../../components/NcName.vue";
import { call } from "../../api.js";
import QcExtra from "./QcExtra.vue";
import { useLoad } from "../../load.js";
import { n0 } from "../../format.js";
import { __ } from "../../i18n.js";

// xn.cl (SCR-DSK-033): qc_plan.list_plans, một lần gọi cho cả danh sách (NORM-115 G25).
export default {
	name: "XnQcPlan",
	components: { NcScreen, NcForm, NcName },
	props: { arg: { type: String, default: "" }, readOnly: Boolean },
	setup(props) {
		const { state, data, error, reload } = useLoad(() => call("normcore.api.qc_plan.list_plans"));
		return { preset: props.arg.startsWith("+test_system=") ? { test_system: props.arg.slice(13) } : {}, state, error, reload, rows: computed(() => data.value || []), n0, QcExtra, link: (name) => "#xn.cl/" + encodeURIComponent(name), __ };
	},
};
</script>
