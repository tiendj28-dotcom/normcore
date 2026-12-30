<template>
	<div>
	<div v-if="!arg.startsWith('yc:') || arg === 'yc:'" class="nc-tabs"><div class="seg"><a href="#tk.rs" :aria-current="arg ? null : 'page'">{{ __("Cần rà soát") }}</a><a href="#tk.rs/yc:" :aria-current="arg ? 'page' : null">{{ __("Yêu cầu sửa quy trình") }}</a></div></div>
	<NcForm v-if="arg.startsWith('yc:') && arg.length > 3" :key="arg" doctype="NC Procedure Change Request" :name="arg.slice(3)" :label="__('yêu cầu sửa quy trình')" back="#tk.rs/yc:" :after="ChangeRequest" :read-only="readOnly" />
	<NcList v-else-if="arg" doctype="NC Procedure Change Request" :title="__('Yêu cầu sửa quy trình')" :sub="__('Đề xuất từ bàn so sánh giá, chờ trưởng khoa của khoa chủ trì xử lý.')" :columns="[['procedure', 'Quy trình'], ['proposed_change', 'Đề xuất thay đổi'], ['requested_by', 'Người yêu cầu'], ['status', 'Trạng thái']]" :filters="[['status', 'Trạng thái', STATUS]]" :open="(n) => '#tk.rs/yc:' + encodeURIComponent(n)" :read-only="readOnly" />
	<NcScreen v-else :title="__('Rà soát quy trình')" :sub="__('Quy trình đã ban hành bị đánh dấu cần rà soát.')" :state="state" :error="error" :read-only="readOnly" @retry="reload">
		<section class="card" style="flex:1 1 560px">
			<div class="tw">
				<table class="t">
					<thead><tr><th>{{ __("Quy trình") }}</th><th>{{ __("Khoa") }}</th><th>{{ __("Số quyết định") }}</th><th>{{ __("Hiệu lực") }}</th><th></th></tr></thead>
					<tbody>
						<template v-for="r in rows" :key="r.name"><tr>
							<td><NcName :name="r.technical_service_label" :code="r.name" /></td><td>{{ r.department_label || r.department }}</td><td>{{ r.decision_no }}</td><td>{{ ngay(r.effective_date) }}</td>
							<td><div class="acts"><a class="b s" :href="'#tk.xem/' + encodeURIComponent(r.name)">{{ __("Mở") }}</a>
								<template v-if="r.can_act && !readOnly">
									<a v-if="r.pending_revision" class="b s" :href="'#tk.xem/' + encodeURIComponent(r.pending_revision)">{{ __("Bản sửa đang làm") }}</a>
									<button v-else type="button" class="b s" :disabled="busy" @click="revise(r)">{{ __("Tạo phiên bản sửa đổi") }}</button>
									<button type="button" class="b s" @click="((dlg = r), (reason = note = ''))">{{ __("Không cần sửa") }}</button>
								</template></div></td>
						</tr>
						<tr v-if="r.citations && r.citations.length"><td colspan="5"><ul class="note w"><li v-for="c in r.citations" :key="c.row"><b>{{ c.doc_number }}{{ c.section_no ? " · " + c.section_no : "" }}</b> {{ c.heading || "" }} · {{ c.reason }}{{ c.expiry_date ? " · " + __("hết hiệu lực {0}", [ngay(c.expiry_date)]) : "" }} · {{ c.target_section || __("Bước {0}", [c.target_step_id]) }}<template v-if="c.replacements && c.replacements.length"> · {{ __("thay bằng {0}", [c.replacements.map((x) => x.doc_number || x).join(", ")]) }}</template></li></ul></td></tr>
						</template>
						<tr v-if="!rows.length"><td colspan="5" class="mut">{{ __("Không có quy trình nào cần rà soát.") }}</td></tr>
					</tbody>
				</table>
			</div>
		</section>
		<p v-if="note && !dlg" class="note e" role="alert">{{ note }}</p>
		<NcConfirm v-if="dlg" :title="__('Kết luận không cần sửa')" :ok-label="__('Không cần sửa')" :identity="{ name: dlg.technical_service_label, code: dlg.name }" :consequence="__('Quy trình rời khỏi danh sách cần rà soát. Lý do được lưu trong nhật ký của quy trình.')" :valid="!!reason.trim()" :busy="busy" :error="note" @close="dlg = null" @ok="dismiss">
			<label>{{ __("Lý do") }} *<textarea v-model="reason" rows="3"></textarea></label>
		</NcConfirm>
	</NcScreen>
	</div>
</template>

<script>
import { computed, ref } from "vue";
import NcScreen from "../../components/NcScreen.vue";
import NcConfirm from "../../components/NcConfirm.vue";
import NcForm from "../../components/NcForm.vue";
import NcList from "../../components/NcList.vue";
import NcName from "../../components/NcName.vue";
import ChangeRequest from "./ChangeRequest.vue";
import { withNames } from "../../names.js";
import { call } from "../../api.js";
import { useLoad, useWork, toastNext } from "../../load.js";
import { ngay } from "../../format.js";
import { __ } from "../../i18n.js";

const STATUS = ["Mới", "Đã tiếp nhận", "Đã thực hiện", "Từ chối"].map((x) => [x, x]);
// tk.rs (SCR-DSK-012; NORM-115 T61): review.get_review_queue, dismiss_review; #tk.rs/yc: yêu cầu sửa quy trình (FR-ADJ-007).
export default {
	name: "TkReview",
	components: { NcScreen, NcConfirm, NcForm, NcList, NcName },
	props: { arg: { type: String, default: "" }, readOnly: Boolean },
	setup() {
		const { state, data, error, reload } = useLoad(async () => {
			const r = await call("normcore.api.review.get_review_queue");
			return withNames(r.rows || r, ["technical_service", "department"]);
		});
		const { busy, note, work } = useWork();
		const dlg = ref(null);
		const reason = ref("");
		return {
			STATUS, ChangeRequest, busy, note, dlg, reason,
			dismiss: async () => {
				const r = dlg.value;
				if (!(await work(() => call("normcore.api.review.dismiss_review", { procedure: r.name, reason: reason.value.trim() }), __("Đã kết luận không cần sửa: {0}", [r.name])))) return;
				dlg.value = null;
				reload();
			},
			revise: (r) =>
				work(async () => {
					const out = await call("normcore.api.procedure.create_revision", { procedure: r.name });
					toastNext(__("Đã tạo phiên bản sửa đổi {0}", [out.name]));
					location.hash = "#bs.soan/" + encodeURIComponent(out.name);
				}),
			rows: computed(() => data.value || []), state, error, reload, ngay, __ };
	},
};
</script>
