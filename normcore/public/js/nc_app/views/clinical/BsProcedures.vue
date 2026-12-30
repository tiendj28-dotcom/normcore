<template>
	<NcScreen :title="__('Quy trình')" :sub="__('Danh sách quy trình theo trạng thái.')" :state="state" :error="error" :read-only="readOnly" @retry="reload">
		<section class="card" style="flex:1 1 560px">
			<div class="seg" role="group" :aria-label="__('Trạng thái')">
				<button v-for="s in STATES" :key="s[0]" type="button" :class="{ on: filter === s[0] }" :aria-pressed="filter === s[0]" @click="filter = s[0]">{{ __(s[1]) }} <small>({{ count(s[0]) }})</small></button>
			</div>
			<div class="tbar"><label>{{ __("Tìm") }}<input v-model="q" type="search" :placeholder="__('Tên dịch vụ, khoa hoặc mã')" /></label></div>
			<div class="tw">
				<table class="t">
					<thead><tr><th>{{ __("Quy trình") }}</th><th>{{ __("Khoa") }}</th><th>{{ __("Phiên bản") }}</th><th>{{ __("Trạng thái") }}</th><th v-if="canWithdraw">{{ __("Số quyết định") }}</th><th v-if="canWithdraw">{{ __("Ngày hiệu lực") }}</th><th></th></tr></thead>
					<tbody>
						<tr v-for="r in page" :key="r.name">
							<td><NcName :name="r.service_name" :code="r.name" /></td><td>{{ r.department_name }}</td><td class="num">{{ r.version_no }}</td>
							<td><span class="tag" :class="r.needs_review ? 'w' : ''">{{ r.workflow_state }}{{ r.needs_review ? " · " + __("Cần rà soát") : "" }}</span>
								<span v-if="r.last_return" class="tag e">{{ __("Bị trả lại") }}</span>
								<small v-if="r.last_return" class="mut">{{ __("Cấp {0}: {1}", [r.last_return.level, r.last_return.reason || "—"]) }}</small></td>
							<td v-if="canWithdraw">{{ r.decision_no || "—" }}</td><td v-if="canWithdraw">{{ ngay(r.effective_date) }}</td>
							<td><div class="acts"><a class="b s" :href="'#' + openIn + '/' + encodeURIComponent(r.name)">{{ __("Mở") }}</a>
								<button v-if="canWithdraw && !readOnly && r.workflow_state === 'Đã ban hành'" type="button" class="b s" @click="ask(r)">{{ __("Thu hồi") }}</button></div></td>
						</tr>
						<tr v-if="!rows.length"><td :colspan="canWithdraw ? 7 : 5" class="mut">{{ __("Không có quy trình ở trạng thái này.") }}</td></tr>
					</tbody>
				</table>
			</div>
			<NcPager :start="start" :total="rows.length" @go="start = $event" />
		</section>
		<NcConfirm v-if="withdrawing" :title="__('Thu hồi quy trình')" :ok-label="__('Thu hồi')" :identity="{ name: withdrawing.service_name, code: withdrawing.name, sub: [withdrawing.department_name, 'v' + withdrawing.version_no].join(' · ') }" :consequence="__('Quy trình hết hiệu lực; không dùng cho định mức mới.')" :valid="!!reason.trim()" :busy="busy" :error="err" @close="withdrawing = null" @ok="withdraw">
			<label>{{ __("Lý do (bắt buộc)") }} *<textarea v-model="reason" rows="3"></textarea></label>
		</NcConfirm>
	</NcScreen>
</template>

<script>
import { computed, ref, watch } from "vue";
import NcScreen from "../../components/NcScreen.vue";
import NcConfirm from "../../components/NcConfirm.vue";
import { ngay } from "../../format.js";
import NcName from "../../components/NcName.vue";
import NcPager from "../../components/NcPager.vue";
import { call } from "../../api.js";
import { useLoad, toast } from "../../load.js";
import { __ } from "../../i18n.js";

// bs.ds / gd.ds (SCR-DSK-007): procedure.list_procedures.
const STATES = [
	["", "Tất cả"], ["Nháp", "Nháp"], ["returned", "Bị trả lại"], ["Chờ trưởng khoa duyệt", "Chờ trưởng khoa"], ["Chờ hội đồng thẩm định", "Chờ hội đồng"],
	["Chờ ban hành", "Chờ ban hành"], ["Đã ban hành", "Đã ban hành"], ["Đã thu hồi", "Đã thu hồi"], ["Đã thay thế", "Bị thay thế"],
];
const MATCH = {
	"": () => true,
	returned: (r) => r.workflow_state === "Nháp" && !!r.last_return,
};
const matches = (key, r) => (MATCH[key] ? MATCH[key](r) : r.workflow_state === key);
export default {
	name: "BsProcedures",
	components: { NcScreen, NcConfirm, NcName, NcPager },
	props: { initial: { type: String, default: "" }, canWithdraw: Boolean, readOnly: Boolean },
	setup(props) {
		const filter = ref(props.initial);
		const { state, data, error, reload } = useLoad(() => call("normcore.api.procedure.list_procedures", {}));
		const q = ref("");
		const start = ref(0);
		watch([filter, q], () => (start.value = 0));
		const rows = computed(() => {
			const t = q.value.trim().toLowerCase();
			return (data.value || []).filter((r) => matches(filter.value, r) && (!t || [r.name, r.service_name, r.department_name, r.decision_no].join(" ").toLowerCase().includes(t)));
		});
		const withdrawing = ref(null);
		const reason = ref("");
		const err = ref("");
		const busy = ref(false);
		async function withdraw() {
			busy.value = true;
			err.value = "";
			try {
				await call("normcore.api.procedure_workflow.apply_action", { procedure: withdrawing.value.name, action: "Thu hồi", reason: reason.value });
				toast(__("Đã thu hồi: {0} · {1}", [withdrawing.value.service_name, withdrawing.value.name]));
				withdrawing.value = null;
				reason.value = "";
				await reload();
			} catch (e) {
				err.value = e.message;
			} finally {
				busy.value = false;
			}
		}
		return { withdrawing, reason, err, busy, withdraw, ask: (r) => ((withdrawing.value = r), (reason.value = "")), STATES, filter, q, start, rows, page: computed(() => rows.value.slice(start.value, start.value + 50)), openIn: props.canWithdraw ? "gd.xem" : "bs.soan", count: (key) => (data.value || []).filter((r) => matches(key, r)).length, state, error, reload, ngay, __ };
	},
};
</script>
