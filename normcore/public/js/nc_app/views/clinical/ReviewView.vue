<template>
	<NcScreen :title="p ? p.service_name || p.name : __('Xem quy trình')" :sub="sub" :state="state" :error="error" :read-only="readOnly" @retry="reload">
		<template v-if="p && r">
			<section class="card" style="flex:2 1 560px">
				<div v-for="(f, i) in facts" :key="'f' + i" class="note" :class="f.tone"><strong>{{ f.title }}</strong> {{ f.text }} <a v-for="l in f.links" :key="l.href" class="b s" :href="l.href">{{ l.label }}</a></div>
				<div v-for="s in p.sections.filter((x) => x.key !== 'steps')" :id="'phan-' + s.key" :key="s.key" tabindex="-1">
					<h2>{{ s.title }} <span v-for="t in tagsOf('section:' + s.label)" :key="t" class="tag" :class="RELATION_TONE[t]">{{ t }}</span>
						<button v-if="canWrite" type="button" class="b s" @click="aim('section', s.label, s.title)">{{ __("Ghi ý kiến") }}</button></h2>
					<ReviewComments :rows="r.comments_by_section[s.label]" :can-resolve="canResolve" @resolve="resolve" />
					<details v-if="citesOf('section', s.label).length"><summary>{{ __("{0} trích dẫn", [citesOf('section', s.label).length]) }}</summary>
						<ul class="ql"><li v-for="c in citesOf('section', s.label)" :key="c.name" class="note" :class="c.relation === 'Theo hướng dẫn' ? '' : 'w'"><span class="tag" :class="RELATION_TONE[c.relation]">{{ c.relation }}</span> <a v-if="c.legal_section" :href="sectionHref(c.legal_section)">{{ c.section_label || c.legal_section }}</a><span v-else>{{ c.section_label || "" }}</span><p v-if="c.quote" class="pre">“{{ c.quote }}”</p><p v-if="c.deviation_reason" class="mut">{{ __("Lý do khác biệt") }}: {{ c.deviation_reason }}</p></li></ul></details>
					<div v-if="p.sections_html && p.sections_html[s.key]" class="rich" v-html="p.sections_html[s.key]"></div>
					<p v-else class="mut">—</p>
				</div>
				<h2 id="phan-steps" tabindex="-1">{{ __("Các bước tiến hành") }}</h2>
				<div class="tw"><table class="t">
					<thead><tr><th>{{ __("Mã") }}</th><th>{{ __("Tên bước") }}</th><th>{{ __("Mô tả") }}</th><th>{{ __("Nguồn lực") }}</th><th v-if="canWrite"></th></tr></thead>
					<tbody v-for="g in groups" :key="g.phase">
						<tr class="grp"><th colspan="5">{{ g.phase }}</th></tr>
						<tr v-for="st in g.steps" :id="'buoc-' + st.step_id" :key="st.step_id" tabindex="-1"><td class="mut">{{ st.step_id }}</td><td>{{ st.step_title }} <span v-for="t in tagsOf('step:' + st.step_id)" :key="t" class="tag" :class="RELATION_TONE[t]">{{ t }}</span></td><td><span class="pre">{{ st.description }}</span><ReviewComments :rows="r.comments_by_step[st.step_id]" :can-resolve="canResolve" @resolve="resolve" />
					<details v-if="citesOf('step', st.step_id).length"><summary>{{ __("{0} trích dẫn", [citesOf('step', st.step_id).length]) }}</summary>
						<ul class="ql"><li v-for="c in citesOf('step', st.step_id)" :key="c.name" class="note" :class="c.relation === 'Theo hướng dẫn' ? '' : 'w'"><span class="tag" :class="RELATION_TONE[c.relation]">{{ c.relation }}</span> <a v-if="c.legal_section" :href="sectionHref(c.legal_section)">{{ c.section_label || c.legal_section }}</a><span v-else>{{ c.section_label || "" }}</span><p v-if="c.quote" class="pre">“{{ c.quote }}”</p><p v-if="c.deviation_reason" class="mut">{{ __("Lý do khác biệt") }}: {{ c.deviation_reason }}</p></li></ul></details></td>
							<td><div v-for="x in resOf(st)" :key="x.resource_row_id">{{ x.resource_text }} · {{ nq(x.quantity) }} {{ x.uom }}<template v-if="x.headcount > 1"> × {{ __("{0} người", [x.headcount]) }}</template></div><span v-if="!resOf(st).length" class="tag w">{{ __("Chưa có nguồn lực") }}</span></td>
							<td v-if="canWrite"><button type="button" class="b s" @click="aim('step', st.step_id, st.step_title)">{{ __("Ghi ý kiến") }}</button></td></tr>
					</tbody>
					<tbody v-if="!p.steps.length"><tr><td colspan="5" class="mut">{{ __("Chưa có bước nào.") }}</td></tr></tbody>
				</table></div>
				<Citations :procedure="arg" :rows="p.citations" :steps="p.steps" :sections="p.sections" />
			</section>
			<section class="card" style="flex:1 1 300px">
				<h2>{{ __("Cần xem trước") }} ({{ r.deviations.length }})</h2>
				<p v-if="!r.deviations.length" class="mut">{{ __("Không có chỗ nào khác hướng dẫn hoặc chưa có căn cứ.") }}</p>
				<ul v-else class="ql"><li v-for="d in r.deviations" :key="d.idx" class="note w"><span class="tag" :class="RELATION_TONE[d.relation]">{{ d.relation }}</span> <b>{{ d.target_step_id ? __("Bước {0}", [d.target_step_id]) : sectionTitle(d.target_section) }}</b>
					<p v-if="d.quote" class="pre">“{{ d.quote }}”</p><p v-if="d.relation === 'Khác biệt'">{{ __("Lý do") }}: {{ d.deviation_reason || __("chưa ghi") }}</p>
					<button type="button" class="b s" @click="goPlace(d.target_step_id ? 'buoc-' + d.target_step_id : 'phan-' + sectionKey(d.target_section))">{{ __("Đến chỗ này") }}</button></li></ul>
				<CouncilNote :row="r.council_conclusion" />
				<h2>{{ __("Lần gửi") }}</h2>
				<p><span class="tag" :class="r.submit_count > 1 ? 'w' : ''">{{ r.submit_count > 1 ? __("Gửi lại lần {0}", [r.submit_count]) : __("Gửi lần đầu") }}</span> · {{ p.workflow_state }} <span v-if="p.ai_log" class="tag t">{{ __("AI soạn") }}</span></p>
				<div v-if="r.last_return" class="note w">
					<strong>{{ __("Lần trước bị trả ở cấp {0}", [r.last_return.level]) }}</strong>
					<p>{{ r.last_return.by_name || r.last_return.by }} · {{ ngayGio(r.last_return.at) }}</p>
					<p class="pre">{{ r.last_return.reason || "—" }}</p>
				</div>
				<h2>{{ __("Cảnh báo nội dung") }}</h2>
				<p v-if="!warnLines.length" class="mut">{{ __("Không có cảnh báo.") }}</p>
				<ul v-else><li v-for="(w, i) in warnLines" :key="i">{{ w.text }} <button v-if="w.place" type="button" class="b s" @click="goPlace(w.place)">{{ __("Đến chỗ này") }}</button></li></ul>
				<h2>{{ __("Tải về và phiên bản") }}</h2>
				<div class="acts"><a class="b s" :href="file('pdf')">PDF</a><a class="b s" :href="file('docx')">DOCX</a>
					<button v-if="p.version_no > 1" type="button" class="b s" :aria-expanded="comparing ? 'true' : 'false'" @click="comparing = !comparing">{{ __("So sánh phiên bản") }}</button>
					<button v-if="normFrom && !readOnly" type="button" class="b s" :disabled="norm.busy" @click="norm.start(normFrom)">{{ __("Tạo bộ định mức") }}</button></div>
				<p v-if="norm.error && !norm.pick" class="note e" role="alert">{{ norm.error }}</p>
				<h2 id="y-kien" tabindex="-1">{{ __("Ý kiến chung") }} ({{ r.comments_general.length }})</h2>
				<p v-if="r.open_comments" class="mut">{{ __("{0} ý kiến chưa xử lý trong cả quy trình", [r.open_comments]) }}</p>
				<ReviewComments :rows="r.comments_general" :can-resolve="canResolve" @resolve="resolve" />
				<form v-if="canWrite" ref="box" @submit.prevent="addComment">
					<p v-if="target.key"><span class="tag t">{{ target.kind === "step" ? __("Bước {0}: {1}", [target.key, target.title]) : __("Phần: {0}", [target.title]) }}</span> <button type="button" class="b s" @click="aim()">{{ __("Chuyển thành ý kiến chung") }}</button></p>
					<label>{{ target.key ? __("Ý kiến cho mục đang chọn") : __("Ghi ý kiến chung") }}<textarea ref="input" v-model="comment" rows="3"></textarea></label>
					<button type="submit" class="b" :disabled="busyC || !comment.trim()">{{ __("Ghi ý kiến") }}</button>
				</form>
			</section>
			<VersionDiff v-if="comparing" :procedure="arg" :base="p.previous_version || ''" :target="arg" closable @close="comparing = false" />
			<NcActivity doctype="NC Clinical Procedure" :name="arg" />
		</template>
		<template v-if="p && r && !readOnly" #act>
			<div v-if="note" class="note e" role="alert"><ul><li v-for="(l, i) in note.split('\n')" :key="i">{{ l }} <button v-if="placeOf(l, p)" type="button" class="b s" @click="goPlace(placeOf(l, p))">{{ __("Đến chỗ này") }}</button></li></ul></div>
			<p>{{ r.actions.length ? __("Chọn một việc cho quy trình này.") : __("Bạn không có việc nào cho quy trình này ở trạng thái hiện tại.") }}</p>
			<div class="bs">
				<button v-for="a in r.actions" :key="a" type="button" class="b" :class="{ p: a !== 'Từ chối' }" :disabled="busy" @click="open(card, a)">{{ __(a) }}</button>
			</div>
		</template>
		<NcConfirm v-if="confirm" :title="confirm.title" :ok-label="confirm.ok" :identity="identity(confirm.card)" :consequence="confirm.consequence" :warnings="confirm.warnings" :busy="busy" :valid="valid" :error="dlgError" @close="confirm = null" @ok="submit">
			<template v-if="confirm.action === 'Ban hành'">
				<CouncilNote :row="confirm.conclusion" />
				<label>{{ __("Số quyết định ban hành") }} *<input v-model="decision" type="text" /></label>
				<label>{{ __("Ngày hiệu lực") }} *<input v-model="effective" type="date" /></label>
			</template>
			<label v-else-if="confirm.field">{{ confirm.field.label }}{{ confirm.field.required ? " *" : "" }}<textarea v-model="reason" rows="3"></textarea></label>
		</NcConfirm>
		<NcConfirm v-if="norm.pick" :title="__('Tạo bộ định mức')" :ok-label="__('Tạo bộ định mức')" :identity="identity(card)" :consequence="__('Tạo bộ định mức ở Nháp từ nguồn lực của quy trình này.')" :valid="!norm.pick.required || !!norm.system" :busy="norm.busy" :error="norm.error" @close="norm.pick = null" @ok="norm.create">
			<label v-if="norm.pick.systems.length">{{ __("Hệ thống xét nghiệm") }} *<select v-model="norm.system"><option value="">—</option><option v-for="s in norm.pick.systems" :key="s.name" :value="s.name">{{ s.name }}{{ s.open_set ? " · " + __("đang có bộ nháp {0}", [s.open_set]) : "" }}</option></select></label>
			<p v-if="norm.pick.template" class="mut">{{ __("Áp mẫu định mức {0}.", [norm.pick.template]) }}</p>
		</NcConfirm>
		<section v-if="!arg" class="card"><p class="mut">{{ __("Mở một quy trình từ danh sách để xem.") }}</p></section>
	</NcScreen>
</template>

<script>
import { computed, nextTick, reactive, ref, watch } from "vue";
import NcScreen from "../../components/NcScreen.vue";
import NcConfirm from "../../components/NcConfirm.vue";
import NcActivity from "../../components/NcActivity.vue";
import CouncilNote from "../../components/CouncilNote.vue";
import ReviewComments from "../../components/ReviewComments.vue";
import VersionDiff from "../../components/VersionDiff.vue";
import Citations from "./Citations.vue";
import { call } from "../../api.js";
import { canReview, checkOf, goPlace, identityOf, loadFacts, placeOf, sectionHref, useApproval, useNormStart } from "../../approval.js";
import { useLoad, toast } from "../../load.js";
import { ngayGio, nq } from "../../format.js";
import { __ } from "../../i18n.js";

const PHASES = ["Chuẩn bị", "Thực hiện", "Theo dõi", "Kết thúc"];
const RELATION_TONE = { "Theo hướng dẫn": "p", "Khác biệt": "w", "Chưa có căn cứ": "e" };
// tk.xem, hd.xem, gd.xem (NORM-115 UI 3.3): màn xem chỉ đọc một quy trình đang chờ duyệt; thanh hành động theo get_review.actions.
export default {
	name: "ReviewView",
	components: { NcScreen, NcConfirm, NcActivity, CouncilNote, ReviewComments, VersionDiff, Citations },
	props: { arg: { type: String, default: "" }, readOnly: Boolean },
	setup(props) {
		const { state, data, error, reload, refresh } = useLoad(async () => props.arg && ({
			p: await call("normcore.api.procedure.get_procedure", { name: props.arg }),
			r: await call("normcore.api.procedure_workflow.get_review", { procedure: props.arg }),
			chk: await call("normcore.api.procedure_workflow.get_submit_check", { procedure: props.arg }),
		}));
		const { confirm, reason, decision, effective, busy, note, dlgError, valid, open, submit } = useApproval(async () => {
			await reload();
		});
		const p = computed(() => (data.value && data.value.p ? data.value.p : null));
		const r = computed(() => (data.value ? data.value.r : null));
		const card = computed(() => (p.value ? { name: p.value.name, service_name: p.value.service_name, department_name: p.value.department_name, version_no: p.value.version_no } : null));
		const facts = ref([]);
		const comparing = ref(false);
		const norm = reactive(useNormStart());
		watch(p, async (v) => {
			if (!v) return;
			if (v.workflow_state === "Đã ban hành" && !props.readOnly) norm.load(v.technical_service);
			facts.value = await loadFacts(v, r.value);
		});
		const sectionOf = (label) => p.value.sections.find((s) => s.label === label) || { key: "", title: label || __("Chung") };
		const comment = ref("");
		const busyC = ref(false);
		const input = ref(null);
		const target = reactive({ kind: "", key: "", title: "" });
		function aim(kind, key, title) {
			Object.assign(target, { kind: kind || "", key: key || "", title: title || "" });
			if (kind) nextTick(() => input.value && input.value.focus());
		}
		async function resolve(c) {
			try {
				await call("normcore.api.procedure_workflow.set_comment_resolved", { name: c.name, resolved: c.resolved ? 0 : 1 });
				toast(c.resolved ? __("Đã mở lại ý kiến") : __("Đã đánh dấu xử lý ý kiến"));
				await refresh();
			} catch (e) {
				note.value = e.message;
			}
		}
		async function addComment() {
			busyC.value = true;
			try {
				await call("normcore.api.procedure_workflow.add_review_comment", { procedure: props.arg, comment: comment.value.trim(), target_section: target.kind === "section" ? target.key : null, target_step_id: target.kind === "step" ? target.key : null });
				toast(target.key ? __("Đã ghi ý kiến: {0}", [target.title]) : __("Đã ghi ý kiến chung: {0}", [props.arg]));
				comment.value = "";
				aim();
				await refresh();
			} catch (e) {
				note.value = e.message;
			} finally {
				busyC.value = false;
			}
		}
		const groups = computed(() => (p.value ? PHASES.map((phase) => ({ phase, steps: p.value.steps.filter((x) => x.phase === phase) })).filter((g) => g.steps.length) : []));
		const warnLines = computed(() => {
			if (!data.value || !data.value.chk) return [];
			const seen = checkOf(data.value.chk, p.value, r.value);
			return [...seen.errors, ...seen.warnings];
		});
		return {
			state, error, reload, p, r, card, groups, warnLines, confirm, reason, decision, effective, busy, note, dlgError, valid, open, submit, comment, busyC, addComment,
			facts, comparing, norm, RELATION_TONE, goPlace, placeOf, sectionHref,
			normFrom: computed(() => (p.value && p.value.workflow_state === "Đã ban hành" ? norm.sources.find((s) => s.procedure === p.value.name) : null)),
			sectionTitle: (label) => sectionOf(label).title,
			sectionKey: (label) => sectionOf(label).key,
			tagsOf: (key) => p.value.relations[key] || [],
			citesOf: (kind, key) => p.value.citations.filter((c) => (kind === "step" ? c.target_step_id === key : !c.target_step_id && c.target_section === key)),
			file: (kind) => "/api/method/normcore.api.procedure_workflow.download_" + kind + "?procedure=" + encodeURIComponent(props.arg),
			canResolve: computed(() => !props.readOnly && canReview()),
			canWrite: computed(() => !props.readOnly && canReview() && !!p.value && p.value.workflow_state.startsWith("Chờ")),
			input, target, aim, resolve, nq, resOf: (st) => p.value.resources.filter((x) => x.step_id === st.step_id),
			sub: computed(() => (p.value ? [p.value.name, p.value.department_name, p.value.workflow_state].filter(Boolean).join(" · ") : "")),
			identity: identityOf, ngayGio, __,
		};
	},
};
</script>
