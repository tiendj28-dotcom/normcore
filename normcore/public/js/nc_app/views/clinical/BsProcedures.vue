<template>
	<NcScreen :title="__('Quy trình')" :sub="__('Danh sách quy trình theo trạng thái.')" :state="state" :error="error" @retry="reload">
		<section class="card" style="flex:1 1 560px">
			<div class="seg" role="group" :aria-label="__('Trạng thái')">
				<button v-for="s in STATES" :key="s[0]" type="button" :class="{ on: filter === s[0] }" :aria-pressed="filter === s[0]" @click="filter = s[0]">{{ __(s[1]) }}</button>
			</div>
			<div class="tw">
				<table class="t">
					<thead><tr><th>{{ __("Quy trình") }}</th><th>{{ __("Khoa") }}</th><th>{{ __("Phiên bản") }}</th><th>{{ __("Trạng thái") }}</th><th></th></tr></thead>
					<tbody>
						<tr v-for="r in rows" :key="r.name">
							<td>{{ r.name }}</td><td>{{ r.department }}</td><td class="num">{{ r.version_no }}</td>
							<td><span class="tag" :class="r.needs_review ? 'w' : ''">{{ r.workflow_state }}{{ r.needs_review ? " · " + __("Cần rà soát") : "" }}</span></td>
							<td><a class="b" :href="'#bs.soan/' + r.name">{{ __("Mở") }}</a></td>
						</tr>
						<tr v-if="!rows.length"><td colspan="5" class="mut">{{ __("Không có quy trình ở trạng thái này.") }}</td></tr>
					</tbody>
				</table>
			</div>
		</section>
	</NcScreen>
</template>

<script>
import { computed, ref } from "vue";
import NcScreen from "../../components/NcScreen.vue";
import { call } from "../../api.js";
import { useLoad } from "../../load.js";
import { __ } from "../../i18n.js";

// bs.ds / gd.ds (SCR-DSK-007): procedure.list_procedures.
const STATES = [["", "Tất cả"], ["Nháp", "Nháp"], ["Chờ trưởng khoa duyệt", "Chờ trưởng khoa"], ["Đã ban hành", "Đã ban hành"]];
export default {
	name: "BsProcedures",
	components: { NcScreen },
	props: { initial: { type: String, default: "" } },
	setup(props) {
		const filter = ref(props.initial);
		const { state, data, error, reload } = useLoad(() => call("normcore.api.procedure.list_procedures", { state: filter.value || null }), [filter]);
		return { STATES, filter, rows: computed(() => data.value || []), state, error, reload, __ };
	},
};
</script>
