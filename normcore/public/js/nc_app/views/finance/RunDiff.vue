<template>
	<details class="card" style="margin:12px 0">
		<summary>{{ __("So với lần tính khác") }}</summary>
		<div class="tbar">
			<label>{{ __("Lần tính so") }}<select v-model="other"><option value="">—</option><option v-for="r in runs" :key="r.name" :value="r.name">{{ r.title || r.name }} · {{ r.name }} · {{ r.status }}</option></select></label>
			<label><input v-model="only" type="checkbox" /> {{ __("Chỉ dịch vụ có thay đổi") }}</label>
			<button type="button" class="b" :disabled="busy || !other" @click="load">{{ busy ? __("Đang so…") : __("So sánh") }}</button>
		</div>
		<p v-if="note" class="note e pre" role="alert">{{ note }}</p>
		<template v-if="d">
			<p>{{ __("{0} dịch vụ, {1} có thay đổi, {2} chỉ có ở lần đang mở, {3} chỉ có ở lần so. Tổng chênh giá thành {4}.", [d.summary.services, d.summary.changed, d.summary.base_only, d.summary.other_only, dg(d.summary.total_diff)]) }}</p>
			<div class="note"><strong>{{ __("Đầu vào khác nhau") }}</strong>
				<ul v-if="d.input_changes.length"><li v-for="(c, i) in d.input_changes" :key="i">{{ c[0] }}: {{ c[1] || "—" }} → {{ c[2] || "—" }}</li></ul><p v-else>{{ __("Hai lần tính cùng đầu vào.") }}</p></div>
			<div class="tw"><table class="t">
				<thead><tr><th>{{ __("Dịch vụ") }}</th><th>{{ __("Khoa") }}</th><th class="num">{{ __("Lần đang mở") }}</th><th class="num">{{ __("Lần so") }}</th><th class="num">{{ __("Chênh") }}</th><th class="num">{{ __("Tỷ lệ") }}</th><th></th></tr></thead>
				<tbody>
					<template v-for="r in d.rows.slice(start, start + 50)" :key="r.service + r.department">
						<tr><td><NcName :name="r.service_name" :code="r.service" /><span v-if="r.presence !== 'both'" class="tag w">{{ r.presence === "base_only" ? __("Chỉ có ở lần đang mở") : __("Chỉ có ở lần so") }}</span></td><td>{{ r.department }}</td><td class="num">{{ dg(r.full_cost.base) }}</td><td class="num">{{ dg(r.full_cost.other) }}</td><td class="num">{{ dg(r.full_cost.diff) }}</td><td class="num">{{ pc(r.full_cost.pct) }}</td>
							<td><button type="button" class="b s" :aria-expanded="opened === r.service + r.department ? 'true' : 'false'" @click="opened = opened === r.service + r.department ? '' : r.service + r.department">{{ __("Cấu phần") }}</button></td></tr>
						<template v-if="opened === r.service + r.department"><tr v-for="c in r.components" :key="c.field"><td colspan="2" class="mut">{{ c.label }}</td><td class="num">{{ dg(c.base) }}</td><td class="num">{{ dg(c.other) }}</td><td class="num">{{ dg(c.diff) }}</td><td class="num">{{ pc(c.pct) }}</td><td></td></tr></template>
					</template>
					<tr v-if="!d.rows.length"><td colspan="7" class="mut">{{ __("Không có dịch vụ nào thay đổi.") }}</td></tr>
				</tbody>
			</table></div>
			<NcPager :start="start" :total="d.rows.length" @go="start = $event" />
			<p v-if="canOpen('tc.tg.ss')"><a :href="'#tc.tg.ss/' + encodeURIComponent('base_run=' + name + (other ? '&other_run=' + other : ''))">{{ __("Mở báo cáo so hai lần tính để tải Excel") }}</a></p>
		</template>
	</details>
</template>

<script>
import { ref, watch } from "vue";
import NcName from "../../components/NcName.vue";
import NcPager from "../../components/NcPager.vue";
import { call } from "../../api.js";
import { useWork } from "../../load.js";
import { dg, pc } from "../../format.js";
import { canOpen } from "../../routes.js";
import { __ } from "../../i18n.js";

// So lần đang mở (gốc) với một lần khác qua costing.compare_runs (FR-COST-013); mọi chênh lệch do máy chủ tính.
export default {
	name: "RunDiff",
	components: { NcName, NcPager },
	props: { name: { type: String, required: true }, runs: { type: Array, required: true } },
	setup(props) {
		const { busy, note, work } = useWork();
		const other = ref("");
		const only = ref(true);
		const d = ref(null);
		const start = ref(0);
		const opened = ref("");
		watch(() => props.name, () => (other.value = ""));
		watch([other, only], () => (d.value = null));
		return {
			canOpen,
			busy, note, other, only, d, start, opened, dg, pc, __,
			load: () => work(async () => {
				start.value = 0;
				d.value = await call("normcore.api.costing.compare_runs", { base_run: props.name, other_run: other.value, only_changed: only.value ? 1 : 0 });
			}),
		};
	},
};
</script>
