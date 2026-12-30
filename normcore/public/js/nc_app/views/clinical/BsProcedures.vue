<template>
	<NcScreen :title="__('Quy trình')" :sub="__('Danh sách quy trình theo trạng thái.')" :state="state" :error="error" :read-only="readOnly" @retry="reload">
		<section v-if="data" class="card" style="flex:1 1 560px">
			<div class="seg" role="group" :aria-label="__('Trạng thái')">
				<button v-for="g in GROUPS" :key="g[0]" type="button" :class="{ on: group === g[0] }" :aria-pressed="group === g[0]" @click="group = g[0]">{{ __(g[1]) }} <small>({{ g[0] === "returned" ? returned.length : data.counts[g[0]] }})</small></button>
			</div>
			<div class="tbar"><label>{{ __("Tìm") }}<input v-model="q" type="search" :placeholder="__('Tên dịch vụ, mã hoặc số quyết định')" @input="onSearch" /></label>
				<label>{{ __("Khoa") }}<select v-model="department"><option value="">{{ __("Tất cả") }}</option><option v-for="d in data.departments" :key="d.name" :value="d.name">{{ d.department_name }}</option></select></label></div>
			<div class="tw">
				<table class="t">
					<thead><tr><th>{{ __("Quy trình") }}</th><th>{{ __("Khoa") }}</th><th>{{ __("Phiên bản") }}</th><th>{{ __("Trạng thái") }}</th><th>{{ __("Quyết định") }}</th><th>{{ __("Cập nhật") }}</th><th></th></tr></thead>
					<tbody>
						<tr v-for="r in page" :key="r.name">
							<td><NcName :name="r.service_name" :code="r.name" /></td><td>{{ r.department_name }}</td><td class="num">{{ r.version_no }}</td>
							<td><span class="tag" :class="r.needs_review ? 'w' : ''">{{ r.workflow_state }}{{ r.needs_review ? " · " + __("Cần rà soát") : "" }}</span>
								<template v-if="returnOf[r.name]"><span class="tag e">{{ __("Bị trả lại") }}</span>
									<small class="mut">{{ __("Cấp {0}: {1}", [returnOf[r.name].level, returnOf[r.name].reason || "—"]) }}</small></template>
								<small v-if="r.waiting_since" class="mut">{{ __("Chờ bạn từ {0}", [ngayGio(r.waiting_since)]) }}</small></td>
							<td>{{ r.decision_no || "—" }}<small v-if="r.effective_date" class="mut"> {{ __("hiệu lực {0}", [ngay(r.effective_date)]) }}</small></td>
							<td>{{ r.modified ? ngayGio(r.modified) : "—" }}</td>
							<td><div class="acts"><a class="b s" :href="'#' + openIn + '/' + encodeURIComponent(r.name)">{{ __("Mở") }}</a>
								<button v-if="canWithdraw && !readOnly && r.workflow_state === 'Đã ban hành'" type="button" class="b s" @click="ask(r)">{{ __("Thu hồi") }}</button></div></td>
						</tr>
						<tr v-if="!page.length"><td colspan="7" class="mut">{{ __("Không có quy trình phù hợp.") }}</td></tr>
					</tbody>
				</table>
			</div>
			<NcPager :start="start" :total="group === 'returned' ? returned.length : data.total" @go="start = $event" />
		</section>
		<NcConfirm v-if="withdrawing" :title="__('Thu hồi quy trình')" :ok-label="__('Thu hồi')" :identity="{ name: withdrawing.service_name, code: withdrawing.name, sub: [withdrawing.department_name, 'v' + withdrawing.version_no].join(' · ') }" :consequence="__('Quy trình hết hiệu lực; không dùng cho định mức mới.')" :valid="!!reason.trim()" :busy="busy" :error="note" @close="withdrawing = null" @ok="withdraw">
			<label>{{ __("Lý do (bắt buộc)") }} *<textarea v-model="reason" rows="3"></textarea></label>
		</NcConfirm>
	</NcScreen>
</template>

<script>
import { computed, ref, watch } from "vue";
import NcScreen from "../../components/NcScreen.vue";
import NcConfirm from "../../components/NcConfirm.vue";
import NcName from "../../components/NcName.vue";
import NcPager from "../../components/NcPager.vue";
import { ngay, ngayGio } from "../../format.js";
import { call } from "../../api.js";
import { useLoad, useWork } from "../../load.js";
import { __ } from "../../i18n.js";

const GROUPS = [["all", "Tất cả"], ["draft", "Nháp"], ["returned", "Bị trả lại"], ["pending", "Đang chờ duyệt"], ["published", "Đã ban hành"], ["review", "Cần rà soát"], ["closed", "Đã thay thế, thu hồi"]];
const START = { "Đã ban hành": "published", "Nháp": "draft" };
const SIZE = 50;
// bs.ds / gd.ds (SCR-DSK-007): procedure_hub.get_procedures lọc, đếm, chia trang ở máy chủ;
// lần trả lại gần nhất của bản Nháp lấy từ procedure.list_procedures (NORM-115 G41).
export default {
	name: "BsProcedures",
	components: { NcScreen, NcConfirm, NcName, NcPager },
	props: { initial: { type: String, default: "" }, canWithdraw: Boolean, readOnly: Boolean },
	setup(props) {
		const group = ref(START[props.initial] || "all");
		const department = ref("");
		const q = ref("");
		const applied = ref("");
		const start = ref(0);
		const { state, data, error, reload, refresh } = useLoad(async () => {
			const [out, drafts] = await Promise.all([
				call("normcore.api.procedure_hub.get_procedures", { search: applied.value || null, department: department.value || null, group: group.value === "returned" ? "draft" : group.value, start: group.value === "returned" ? 0 : start.value }),
				call("normcore.api.procedure.list_procedures", { state: "Nháp", department: department.value || null }),
			]);
			return { ...out, drafts };
		});
		watch([group, department, applied], () => (start.value ? (start.value = 0) : refresh()));
		watch(start, () => refresh());
		let t = 0;
		const returned = computed(() => {
			const words = applied.value.trim().toLowerCase();
			return data.value.drafts.filter((r) => r.last_return && (!words || [r.name, r.service_name, r.technical_service].join(" ").toLowerCase().includes(words)));
		});
		const withdrawing = ref(null);
		const reason = ref("");
		const { busy, note, work } = useWork();
		return {
			GROUPS, group, department, q, start, state, data, error, reload, returned, withdrawing, reason, busy, note, ngay, ngayGio, __,
			onSearch: () => (clearTimeout(t), (t = setTimeout(() => (applied.value = q.value), 300))),
			returnOf: computed(() => Object.fromEntries(data.value.drafts.filter((r) => r.last_return).map((r) => [r.name, r.last_return]))),
			page: computed(() => (group.value === "returned" ? returned.value.slice(start.value, start.value + SIZE) : data.value.rows)),
			openIn: props.canWithdraw ? "gd.xem" : "bs.soan",
			ask: (r) => ((withdrawing.value = r), (reason.value = note.value = "")),
			withdraw: async () => {
				const r = withdrawing.value;
				if (!(await work(() => call("normcore.api.procedure_workflow.apply_action", { procedure: r.name, action: "Thu hồi", reason: reason.value.trim() }), __("Đã thu hồi: {0} · {1}", [r.service_name, r.name])))) return;
				withdrawing.value = null;
				await refresh();
			},
		};
	},
};
</script>
