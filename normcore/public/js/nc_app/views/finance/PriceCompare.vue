<template>
	<NcScreen :title="__('Bàn so sánh giá')" :sub="__('Giá tính của từng dịch vụ so với giá tham chiếu. Số do server tính.')" :state="state" :error="error" read-only @retry="reload">
		<section class="card" style="flex:1 1 100%">
			<label>{{ __("Lần tính giá") }}
				<select v-model="run"><option value="">—</option><option v-for="r in runs" :key="r.name" :value="r.name">{{ r.title || r.name }} · {{ r.status }}</option></select>
			</label>
			<p v-if="note" class="note e" role="alert">{{ note }}</p>
			<p v-if="cmp && cmp.cpi && cmp.cpi.label" class="note">{{ cmp.cpi.label }}</p>
			<div v-if="cmp" class="tw">
				<table class="t">
					<thead><tr><th>{{ __("Dịch vụ") }}</th><th>{{ __("Khoa") }}</th><th class="num">{{ __("Giá tính") }}</th><th class="num">{{ __("Số cơ sở") }}</th><th class="num">{{ __("Thấp nhất") }}</th><th class="num">{{ __("Trung vị") }}</th><th class="num">{{ __("Cao nhất") }}</th><th class="num">{{ __("Lệch (%)") }}</th><th>{{ __("Nhận xét") }}</th></tr></thead>
					<tbody>
						<tr v-for="r in cmp.rows" :key="r.service_cost">
							<td>{{ r.service_name || r.technical_service }}</td><td>{{ r.department }}</td><td class="num">{{ dg(r.calculated_price) }}</td><td class="num">{{ n0(r.count) }}</td>
							<td class="num">{{ dg(r.min) }}</td><td class="num">{{ dg(r.median) }}</td><td class="num">{{ dg(r.max) }}</td><td class="num">{{ r.deviation_pct == null ? "—" : n2(r.deviation_pct) }}</td>
							<td><span class="tag" :class="r.exceeds ? 'w' : ''">{{ r.label }}</span></td>
						</tr>
						<tr v-if="!cmp.rows.length"><td colspan="9" class="mut">{{ __("Lần tính chưa có dịch vụ nào để so sánh.") }}</td></tr>
					</tbody>
				</table>
			</div>
			<p class="mut sm">{{ __("Gợi ý, chọn, kịch bản: làm ở Desk (trang so sánh giá).") }} <a :href="desk('price-compare')" target="_blank" rel="noopener">{{ __("Mở trên Desk") }}</a></p>
		</section>
	</NcScreen>
</template>

<script>
import { computed, ref, watch } from "vue";
import NcScreen from "../../components/NcScreen.vue";
import { call, getList } from "../../api.js";
import { useLoad } from "../../load.js";
import { dg, n0, n2 } from "../../format.js";
import { __ } from "../../i18n.js";
import { deskUrlFromSlug } from "../../desk.js";

// tc.gia.ss (SCR-DSK-026), mức đọc: price_compare.get_comparison. Gợi ý và kịch bản chưa làm trên /nc (mở Desk).
export default {
	name: "PriceCompare",
	components: { NcScreen },
	setup() {
		const { state, data, error, reload } = useLoad(() => getList("NC Costing Run", { status: ["in", ["Đã tính", "Đã khóa"]] }, ["name", "title", "status"], { order_by: "modified desc" }));
		const run = ref("");
		const cmp = ref(null);
		const note = ref("");
		watch(run, async (v) => {
			cmp.value = null;
			note.value = "";
			if (!v) return;
			try {
				cmp.value = await call("normcore.api.price_compare.get_comparison", { run: v });
			} catch (e) {
				note.value = e.message;
			}
		});
		return { state, error, reload, run, cmp, note, runs: computed(() => data.value || []), dg, n0, n2, desk: deskUrlFromSlug, __ };
	},
};
</script>
