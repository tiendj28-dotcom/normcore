<template>
	<NcScreen :title="title" :sub="sub" :state="state" :error="error" :read-only="readOnly" @retry="reload">
		<section class="card" style="flex:1 1 560px">
			<p v-if="proposalScreen"><a class="b" :href="'#' + proposalScreen">{{ __("Phương án giá chờ quyết định") }}</a></p>
			<p v-if="council && secretary" class="mut">{{ __("Thư ký đang giữ việc kết luận: {0}", [secretary.full_name || secretary.user || "—"]) }}
				<a v-if="canChangeSecretary" href="#qt.ts">{{ __("Đổi thư ký") }}</a></p>
			<p v-if="note" class="note e" role="alert">{{ note }}</p>
			<div class="tw">
				<table class="t">
					<thead><tr><th>{{ __("Quy trình") }}</th><th>{{ __("Khoa") }}</th><th>{{ __("Đến từ") }}</th><th>{{ __("Trạng thái") }}</th><th></th></tr></thead>
					<tbody>
						<tr v-for="c in cards" :key="c.name" :style="leaving === c.name ? 'opacity:.3;transition:opacity .3s' : ''">
							<td><NcName :name="c.service_name" :code="c.name" /><span class="mut"> · v{{ c.version_no }}</span>
								<div v-if="c.submit_count > 1" class="mut"><span class="tag w">{{ __("Gửi lại lần {0}", [c.submit_count]) }}</span>
									<span v-if="c.last_return"> {{ __("Lần trước bị trả ở cấp {0}: {1}", [c.last_return.level, c.last_return.reason || "—"]) }}</span></div></td>
							<td>{{ c.department_name }}</td>
							<td>{{ ngay(c.since) }}</td>
							<td><span class="tag" :class="c.overdue ? 'w' : 't'">{{ c.state }}{{ c.overdue ? " · " + __("Quá hạn") : "" }}</span>
								<small v-if="council" class="mut"> {{ __("{0} ý kiến", [c.comment_count || 0]) }}</small></td>
							<td class="nw">
								<a class="b" :href="'#bs.soan/' + c.name">{{ council && !c.actions.length ? __("Xem và ghi ý kiến") : __("Xem") }}</a>
								<template v-if="!readOnly">
									<button v-if="can(c, approveAction)" type="button" class="b p" @click="go(c)">{{ __(approveAction) }}</button>
									<button v-if="can(c, 'Từ chối')" type="button" class="b" @click="ask(c)">{{ __("Từ chối") }}</button>
								</template>
							</td>
						</tr>
						<tr v-if="!cards.length"><td colspan="5" class="mut">{{ council ? __("Không có quy trình nào chờ hội đồng thẩm định.") : __("Không có quy trình nào chờ bạn duyệt.") }}</td></tr>
					</tbody>
				</table>
			</div>
		</section>
		<NcConfirm v-if="confirm" :title="confirm.title" :ok-label="confirm.ok" :identity="identity(confirm.card)" :consequence="confirm.consequence" :warnings="confirm.warnings" :busy="busy" :valid="valid" :error="dlgError" @close="confirm = null" @ok="submit">
			<template v-if="confirm.action === 'Ban hành'">
				<label>{{ __("Số quyết định ban hành") }} *<input v-model="decision" type="text" /></label>
				<label>{{ __("Ngày hiệu lực") }} *<input v-model="effective" type="date" /></label>
			</template>
			<label v-else-if="confirm.field">{{ confirm.field.label }}{{ confirm.field.required ? " *" : "" }}<textarea v-model="reason" rows="3"></textarea></label>
		</NcConfirm>
	</NcScreen>
</template>

<script>
import { computed, ref } from "vue";
import NcScreen from "../../components/NcScreen.vue";
import NcConfirm from "../../components/NcConfirm.vue";
import NcName from "../../components/NcName.vue";
import { call } from "../../api.js";
import { useLoad, toast } from "../../load.js";
import { ngay } from "../../format.js";
import { __ } from "../../i18n.js";

// tk.duyet, hd.td, gd.qd (SCR-DSK-001, 010; NORM-115 UI 3.3, 3.4). Mọi hành động đi qua hộp xác nhận.
// hd.td đọc procedure_workflow.council_queue (thành viên hội đồng thấy hàng chờ, chỉ thư ký có nút); màn khác đọc get_tasks.
const CHECKED = ["Đồng ý", "Thông qua", "Ban hành"];
const TEXT = {
	"Đồng ý": ["Đồng ý quy trình", "Quy trình chuyển sang hội đồng chuyên môn thẩm định.", { label: "Ý kiến (tùy chọn)", required: false }],
	"Thông qua": ["Thông qua quy trình", "Quy trình chuyển sang Chờ ban hành.", { label: "Kết luận thẩm định", required: true }],
	"Ban hành": ["Ban hành quy trình", "Quy trình có hiệu lực từ ngày đã nhập; bản đang hiệu lực (nếu có) bị thay thế.", null],
	"Từ chối": ["Từ chối quy trình", "Quy trình trả về người soạn ở trạng thái Nháp và phải duyệt lại từ trưởng khoa.", { label: "Lý do", required: true }],
};
export default {
	name: "TkApprove",
	components: { NcScreen, NcConfirm, NcName },
	props: {
		readOnly: Boolean,
		titleText: { type: String, default: "Cần quyết định" },
		approveAction: { type: String, default: "Đồng ý" },
		waitState: { type: String, default: "" },
		proposalScreen: { type: String, default: "" },
		council: Boolean,
	},
	setup(props) {
		const { state, data, error, reload } = useLoad(() => (props.council ? call("normcore.api.procedure_workflow.council_queue") : call("normcore.api.procedure_hub.get_tasks")));
		const confirm = ref(null);
		const reason = ref("");
		const decision = ref("");
		const effective = ref("");
		const busy = ref(false);
		const note = ref("");
		const dlgError = ref("");
		const leaving = ref("");
		const cards = computed(() => {
			if (!data.value) return [];
			if (props.council) return data.value.items.map((i) => ({ ...i, state: "Chờ hội đồng thẩm định" }));
			return data.value.cards
				.filter((c) => c.kind === "approve" && (!props.waitState || c.state === props.waitState))
				.map((c) => ({ ...c, actions: [props.approveAction, "Từ chối"] }));
		});
		const can = (c, action) => c.actions.includes(action);
		const title = computed(() => (cards.value.length ? __("{0} quy trình chờ bạn quyết định", [cards.value.length]) : __(props.titleText)));
		const sub = computed(() => (props.council ? __("Hội đồng chuyên môn · Thẩm định") : __("Việc đang chờ bạn quyết định.")));
		const identity = (c) => ({ name: c.service_name, code: c.name, sub: [c.department_name, "v" + c.version_no].filter(Boolean).join(" · ") });
		const valid = computed(() => {
			const c = confirm.value;
			if (!c) return false;
			if (c.action === "Ban hành") return !!decision.value.trim() && !!effective.value;
			return !c.field || !c.field.required || !!reason.value.trim();
		});
		async function open(card, action) {
			note.value = dlgError.value = "";
			reason.value = decision.value = effective.value = "";
			const [t, consequence, field] = TEXT[action];
			const warnings = [];
			if (CHECKED.includes(action)) {
				try {
					const chk = await call("normcore.api.procedure_workflow.get_submit_check", { procedure: card.name });
					if (chk.errors.length) {
						note.value = chk.errors.join(" · ");
						return;
					}
					const w = chk.warnings;
					if (w.empty_sections.length) warnings.push(__("{0} phần văn bản còn trống: {1}", [w.empty_sections.length, w.empty_sections.map((x) => x.label).join(", ")]));
					if (w.steps_without_resources.length) warnings.push(__("{0} bước chưa có nguồn lực: {1}", [w.steps_without_resources.length, w.steps_without_resources.map((x) => x.step_id).join(", ")]));
				} catch (e) {
					note.value = e.message;
					return;
				}
			}
			confirm.value = { card, action, title: __(t), ok: __(action), consequence: __(consequence), field: field && { ...field, label: __(field.label) }, warnings };
		}
		async function submit() {
			const { card, action } = confirm.value;
			busy.value = true;
			dlgError.value = "";
			try {
				const extra = action === "Ban hành" ? { decision_no: decision.value, effective_date: effective.value } : {};
				await call("normcore.api.procedure_workflow.apply_action", { procedure: card.name, action, reason: reason.value.trim() || null, ...extra });
				confirm.value = null;
				toast(__("Đã {0}: {1} · {2}", [action.toLowerCase(), card.service_name || card.name, card.name]));
				leaving.value = card.name; // mờ dần 300 ms rồi mới rút, không để nút dòng kế trượt vào chỗ vừa bấm (G32)
				await new Promise((r) => setTimeout(r, 300));
				leaving.value = "";
				await reload();
			} catch (e) {
				dlgError.value = (e.messages && e.messages.join(" · ")) || e.message;
			} finally {
				busy.value = false;
			}
		}
		const secretary = computed(() => (data.value && data.value.secretary) || null);
		return {
			state, error, reload, cards, title, sub, confirm, reason, decision, effective, busy, note, dlgError, leaving, valid, can, identity, submit, secretary,
			canChangeSecretary: computed(() => !!(data.value && data.value.can_change_secretary)),
			ask: (c) => open(c, "Từ chối"),
			go: (c) => open(c, props.approveAction),
			approveAction: props.approveAction, ngay, __,
		};
	},
};
</script>
