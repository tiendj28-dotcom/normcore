<template>
	<NcScreen :title="p ? p.service_name || p.name : __('Xem quy trình')" :sub="sub" :state="state" :error="error" :read-only="readOnly" @retry="reload">
		<template v-if="p && r">
			<section class="card" style="flex:2 1 560px">
				<div v-for="s in p.sections.filter((x) => x.key !== 'steps')" :key="s.key">
					<h2>{{ s.title }}</h2>
					<div v-if="p.sections_html && p.sections_html[s.key]" class="rich" v-html="p.sections_html[s.key]"></div>
					<p v-else class="mut">—</p>
				</div>
				<h2>{{ __("Các bước tiến hành") }}</h2>
				<table class="t">
					<thead><tr><th>{{ __("Mã") }}</th><th>{{ __("Tên bước") }}</th><th>{{ __("Mô tả") }}</th></tr></thead>
					<tbody v-for="g in groups" :key="g.phase">
						<tr class="grp"><th colspan="3">{{ g.phase }}</th></tr>
						<tr v-for="st in g.steps" :key="st.step_id"><td class="mut">{{ st.step_id }}</td><td>{{ st.step_title }}</td><td>{{ st.description }}</td></tr>
					</tbody>
					<tbody v-if="!p.steps.length"><tr><td colspan="3" class="mut">{{ __("Chưa có bước nào.") }}</td></tr></tbody>
				</table>
			</section>
			<section class="card" style="flex:1 1 300px">
				<h2>{{ __("Lần gửi") }}</h2>
				<p><span class="tag" :class="r.submit_count > 1 ? 'w' : ''">{{ r.submit_count > 1 ? __("Gửi lại lần {0}", [r.submit_count]) : __("Gửi lần đầu") }}</span> · {{ p.workflow_state }}</p>
				<div v-if="r.last_return" class="note w">
					<strong>{{ __("Lần trước bị trả ở cấp {0}", [r.last_return.level]) }}</strong>
					<p>{{ r.last_return.by_name || r.last_return.by }} · {{ ngayGio(r.last_return.at) }}</p>
					<p class="pre">{{ r.last_return.reason || "—" }}</p>
				</div>
				<h2>{{ __("Cảnh báo nội dung") }}</h2>
				<p v-if="!warnLines.length" class="mut">{{ __("Không có cảnh báo.") }}</p>
				<ul v-else><li v-for="(w, i) in warnLines" :key="i">{{ w }}</li></ul>
				<h2>{{ __("Ý kiến") }} ({{ r.comments_general.length }})</h2>
				<ul><li v-for="c in r.comments_general" :key="c.name"><b>{{ c.owner }}</b> · {{ ngayGio(c.creation) }}<br />{{ c.comment }}</li></ul>
				<form v-if="!readOnly && canComment" @submit.prevent="addComment">
					<label>{{ __("Ghi ý kiến") }}<textarea v-model="comment" rows="3"></textarea></label>
					<button type="submit" class="b" :disabled="busyC || !comment.trim()">{{ __("Ghi ý kiến") }}</button>
				</form>
			</section>
		</template>
		<template v-if="p && r && !readOnly" #act>
			<div v-if="note" class="note e" role="alert"><ul><li v-for="(l, i) in note.split('\n')" :key="i">{{ l }}</li></ul></div>
			<p>{{ r.actions.length ? __("Chọn một việc cho quy trình này.") : __("Bạn không có việc nào cho quy trình này ở trạng thái hiện tại.") }}</p>
			<div class="bs">
				<button v-for="a in r.actions" :key="a" type="button" class="b" :class="{ p: a !== 'Từ chối' }" :disabled="busy" @click="open(card, a)">{{ __(a) }}</button>
			</div>
		</template>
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
import { call } from "../../api.js";
import { useApproval, identityOf } from "../../approval.js";
import { useLoad, toast } from "../../load.js";
import { ngayGio } from "../../format.js";
import { __ } from "../../i18n.js";

const PHASES = ["Chuẩn bị", "Thực hiện", "Theo dõi", "Kết thúc"];
// tk.xem, hd.xem, gd.xem (NORM-115 UI 3.3): màn xem chỉ đọc một quy trình đang chờ duyệt; thanh hành động theo get_review.actions.
export default {
	name: "ReviewView",
	components: { NcScreen, NcConfirm },
	props: { arg: { type: String, default: "" }, readOnly: Boolean },
	setup(props) {
		const { state, data, error, reload } = useLoad(async () => ({
			p: await call("normcore.api.procedure.get_procedure", { name: props.arg }),
			r: await call("normcore.api.procedure_workflow.get_review", { procedure: props.arg }),
			chk: await call("normcore.api.procedure_workflow.get_submit_check", { procedure: props.arg }),
		}));
		const { confirm, reason, decision, effective, busy, note, dlgError, valid, open, submit } = useApproval(async () => {
			await reload();
		});
		const p = computed(() => (data.value ? data.value.p : null));
		const r = computed(() => (data.value ? data.value.r : null));
		const card = computed(() => (p.value ? { name: p.value.name, service_name: p.value.service_name, department_name: p.value.department_name, version_no: p.value.version_no } : null));
		const comment = ref("");
		const busyC = ref(false);
		async function addComment() {
			busyC.value = true;
			try {
				await call("normcore.api.procedure_workflow.add_review_comment", { procedure: props.arg, comment: comment.value.trim() });
				comment.value = "";
				toast(__("Đã ghi ý kiến"));
				await reload();
			} catch (e) {
				note.value = e.message;
			} finally {
				busyC.value = false;
			}
		}
		const groups = computed(() => (p.value ? PHASES.map((phase) => ({ phase, steps: p.value.steps.filter((x) => x.phase === phase) })).filter((g) => g.steps.length) : []));
		const warnLines = computed(() => {
			const w = data.value && data.value.chk ? data.value.chk.warnings : null;
			const out = [];
			if (!w) return out;
			if (w.empty_sections.length) out.push(__("{0} phần văn bản còn trống: {1}", [w.empty_sections.length, w.empty_sections.map((x) => x.label).join(", ")]));
			if (w.steps_without_resources.length) out.push(__("{0} bước chưa có nguồn lực: {1}", [w.steps_without_resources.length, w.steps_without_resources.map((x) => x.step_id).join(", ")]));
			return out;
		});
		return {
			state, error, reload, p, r, card, groups, warnLines, confirm, reason, decision, effective, busy, note, dlgError, valid, open, submit, comment, busyC, addComment,
			canComment: computed(() => !!(r.value && p.value && p.value.workflow_state !== "Nháp" && p.value.workflow_state !== "Đã ban hành")),
			sub: computed(() => (p.value ? [p.value.name, p.value.department_name, "v" + p.value.version_no, p.value.workflow_state].filter(Boolean).join(" · ") : "")),
			identity: identityOf, ngayGio, __,
		};
	},
};
</script>
