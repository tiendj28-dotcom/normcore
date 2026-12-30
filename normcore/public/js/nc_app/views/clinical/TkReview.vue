<template>
	<NcScreen :title="__('Rà soát quy trình')" :sub="__('Quy trình đã ban hành bị đánh dấu cần rà soát.')" :state="state" :error="error" :read-only="readOnly" @retry="reload">
		<section class="card" style="flex:1 1 560px">
			<div class="tw">
				<table class="t">
					<thead><tr><th>{{ __("Quy trình") }}</th><th>{{ __("Khoa") }}</th><th>{{ __("Số quyết định") }}</th><th>{{ __("Hiệu lực") }}</th><th></th></tr></thead>
					<tbody>
						<tr v-for="r in rows" :key="r.name">
							<td><NcName :name="r.technical_service_label" :code="r.name" /></td><td>{{ r.department_label || r.department }}</td><td>{{ r.decision_no }}</td><td>{{ ngay(r.effective_date) }}</td>
							<td><a class="b s" :href="'#tk.xem/' + encodeURIComponent(r.name)">{{ __("Mở") }}</a></td>
						</tr>
						<tr v-if="!rows.length"><td colspan="5" class="mut">{{ __("Không có quy trình nào cần rà soát.") }}</td></tr>
					</tbody>
				</table>
			</div>
		</section>
	</NcScreen>
</template>

<script>
import { computed } from "vue";
import NcScreen from "../../components/NcScreen.vue";
import NcName from "../../components/NcName.vue";
import { withNames } from "../../names.js";
import { call } from "../../api.js";
import { useLoad } from "../../load.js";
import { ngay } from "../../format.js";
import { __ } from "../../i18n.js";

// tk.rs (SCR-DSK-012): review.get_review_queue. Hành động tạo phiên bản sửa nằm ở bs.soan.
export default {
	name: "TkReview",
	components: { NcScreen, NcName },
	props: { readOnly: Boolean },
	setup() {
		const { state, data, error, reload } = useLoad(async () => {
			const r = await call("normcore.api.review.get_review_queue");
			return withNames(r.rows || r, ["technical_service", "department"]);
		});
		return { rows: computed(() => data.value || []), state, error, reload, ngay, __ };
	},
};
</script>
