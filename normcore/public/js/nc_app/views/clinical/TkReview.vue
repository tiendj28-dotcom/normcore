<template>
	<div>
	<div v-if="!arg.startsWith('yc:') || arg === 'yc:'" class="nc-tabs"><div class="seg"><a href="#tk.rs" :aria-current="arg ? null : 'page'">{{ __("Cần rà soát") }}</a><a href="#tk.rs/yc:" :aria-current="arg ? 'page' : null">{{ __("Yêu cầu sửa quy trình") }}</a></div></div>
	<NcForm v-if="arg.startsWith('yc:') && arg.length > 3" :key="arg" doctype="NC Procedure Change Request" :name="arg.slice(3)" :label="__('yêu cầu sửa quy trình')" back="#tk.rs/yc:" :after="ChangeRequest" :read-only="readOnly" />
	<NcList v-else-if="arg" doctype="NC Procedure Change Request" :title="__('Yêu cầu sửa quy trình')" :sub="__('Đề xuất từ bàn so sánh giá, chờ trưởng khoa của khoa chủ trì xử lý.')" :columns="[['procedure', 'Quy trình'], ['proposed_change', 'Đề xuất thay đổi'], ['requested_by', 'Người yêu cầu'], ['status', 'Trạng thái']]" :filters="[['status', 'Trạng thái', STATUS]]" :open="(n) => '#tk.rs/yc:' + encodeURIComponent(n)" :read-only="readOnly" />
	<NcScreen v-else :title="__('Rà soát quy trình')" :sub="__('Quy trình đã ban hành bị đánh dấu cần rà soát.')" :state="state" :error="error" :read-only="readOnly" @retry="reload">
		<section class="card" style="flex:1 1 560px">
			<div class="tbar"><NcPicker v-model="department" doctype="NC Department" title-field="department_name" :label="__('Lọc theo khoa')" /></div>
			<div class="tw">
				<table class="t">
					<thead><tr><th>{{ __("Quy trình") }}</th><th>{{ __("Khoa") }}</th><th>{{ __("Phiên bản") }}</th><th>{{ __("Số quyết định") }}</th><th>{{ __("Hiệu lực") }}</th><th></th></tr></thead>
					<tbody>
						<template v-for="r in rows" :key="r.name"><tr>
							<td><NcName :name="r.technical_service_label" :code="r.name" /></td><td>{{ r.department_label || r.department }}</td><td class="num">{{ r.version_no }}</td><td>{{ r.decision_no }}</td><td>{{ ngay(r.effective_date) }}</td>
							<td><div class="acts"><a class="b s" :href="recordOf('NC Clinical Procedure', r.name, r.workflow_state)">{{ __("Mở") }}</a>
								<a v-if="r.pending_revision" class="b s" :href="recordOf('NC Clinical Procedure', r.pending_revision)">{{ __("Bản sửa đang làm") }}</a>
								<template v-if="r.can_act && !readOnly">
									<button v-if="!r.pending_revision" type="button" class="b s" :disabled="busy" @click="((revising = r), (note = ''))">{{ __("Tạo phiên bản sửa đổi") }}</button>
									<button type="button" class="b s" @click="((dlg = r), (reason = note = ''))">{{ __("Không cần sửa") }}</button>
								</template></div></td>
						</tr>
						<tr><td colspan="6"><ul v-if="r.citations.length" class="ql"><li v-for="c in r.citations" :key="c.row" class="note w"><a :href="recordOf('NC Legal Document', c.legal_document)"><b>{{ c.doc_number }}</b></a><template v-if="c.section_no"> · <a v-if="c.legal_section" :href="sectionHref(c.legal_section)">{{ c.section_no }} {{ c.heading || "" }}</a><template v-else>{{ c.section_no }} {{ c.heading || "" }}</template></template> · {{ c.reason }}{{ c.expiry_date ? " · " + __("hết hiệu lực {0}", [ngay(c.expiry_date)]) : "" }} · {{ __("dùng ở {0}", [c.target_step_id ? __("Bước {0}", [c.target_step_id]) : c.target_section || "—"]) }}
							<p v-if="c.quote" class="pre mut">“{{ c.quote }}”</p>
							<p v-for="x in c.replacements || []" :key="x.document">{{ __("Thay bằng") }} <a :href="recordOf('NC Legal Document', x.document)">{{ x.doc_number }}</a> {{ x.title }} · {{ x.scope }}{{ x.sections ? ": " + x.sections : "" }} · {{ __("từ {0}", [ngay(x.from_date)]) }}</p></li></ul>
							<p v-else class="mut">{{ __("Văn bản được trích dẫn hiện còn hiệu lực. Cờ rà soát còn lại từ lần thay đổi trước; xem quy trình rồi kết luận.") }}</p></td></tr>
						</template>
						<tr v-if="!rows.length"><td colspan="6" class="mut">{{ __("Không có quy trình nào cần rà soát.") }}</td></tr>
					</tbody>
				</table>
			</div>
			<NcPager :start="start" :total="total" :size="50" @go="start = $event" />
		</section>
		<p v-if="note && !dlg && !revising" class="note e pre" role="alert">{{ note }}</p>
		<NcConfirm v-if="revising" :title="__('Tạo phiên bản sửa đổi')" :ok-label="__('Tạo phiên bản sửa đổi')" :identity="{ name: revising.technical_service_label, code: revising.name, sub: 'v' + revising.version_no }" :consequence="__('Tạo bản nháp phiên bản kế tiếp để khoa sửa. Bản đang hiệu lực vẫn dùng cho tới khi bản mới được ban hành.')" :busy="busy" :error="note" @close="revising = null" @ok="revise" />
		<NcConfirm v-if="dlg" :title="__('Kết luận không cần sửa')" :ok-label="__('Không cần sửa')" :identity="{ name: dlg.technical_service_label, code: dlg.name }" :consequence="__('Quy trình rời khỏi danh sách cần rà soát. Lý do được lưu trong nhật ký của quy trình.')" :valid="!!reason.trim()" :busy="busy" :error="note" @close="dlg = null" @ok="dismiss">
			<label>{{ __("Lý do") }} *<textarea v-model="reason" rows="3"></textarea></label>
		</NcConfirm>
	</NcScreen>
	</div>
</template>

<script>
import { computed, ref, watch } from "vue";
import NcScreen from "../../components/NcScreen.vue";
import NcConfirm from "../../components/NcConfirm.vue";
import NcForm from "../../components/NcForm.vue";
import NcList from "../../components/NcList.vue";
import NcName from "../../components/NcName.vue";
import NcPager from "../../components/NcPager.vue";
import NcPicker from "../../components/NcPicker.vue";
import ChangeRequest from "./ChangeRequest.vue";
import { withNames } from "../../names.js";
import { call } from "../../api.js";
import { useLoad, useWork, toastNext } from "../../load.js";
import { sectionHref } from "../../approval.js";
import { recordOf } from "../../routes.js";
import { ngay } from "../../format.js";
import { __ } from "../../i18n.js";

const STATUS = ["Mới", "Đã tiếp nhận", "Đã thực hiện", "Từ chối"].map((x) => [x, x]);
// tk.rs (SCR-DSK-012; NORM-115 T61): review.get_review_queue, dismiss_review; #tk.rs/yc: yêu cầu sửa quy trình (FR-ADJ-007).
export default {
	name: "TkReview",
	components: { NcScreen, NcConfirm, NcForm, NcList, NcName, NcPager, NcPicker },
	props: { arg: { type: String, default: "" }, readOnly: Boolean },
	setup() {
		const department = ref("");
		const start = ref(0);
		const revising = ref(null);
		const { state, data, error, reload, refresh } = useLoad(async () => {
			const r = await call("normcore.api.review.get_review_queue", { department: department.value || null, start: start.value, page_length: 50 });
			return { total: r.total, rows: await withNames(r.rows, ["technical_service", "department"]) };
		});
		watch(department, () => (start.value ? (start.value = 0) : refresh()));
		watch(start, () => refresh());
		const { busy, note, work } = useWork();
		const dlg = ref(null);
		const reason = ref("");
		return {
			STATUS, ChangeRequest, department, start, revising, recordOf, sectionHref, total: computed(() => (data.value ? data.value.total : 0)), busy, note, dlg, reason,
			dismiss: async () => {
				const r = dlg.value;
				if (!(await work(() => call("normcore.api.review.dismiss_review", { procedure: r.name, reason: reason.value.trim() }), __("Đã kết luận không cần sửa: {0}", [r.name])))) return;
				dlg.value = null;
				reload();
			},
			revise: () =>
				work(async () => {
					const out = await call("normcore.api.procedure.create_revision", { procedure: revising.value.name });
					toastNext(out.existing ? __("Đã có bản sửa đổi {0}, mở bản đó", [out.name]) : __("Đã tạo phiên bản sửa đổi {0}", [out.name]));
					location.hash = "#bs.soan/" + encodeURIComponent(out.name);
				}),
			rows: computed(() => (data.value ? data.value.rows : [])), state, error, reload, ngay, __ };
	},
};
</script>
