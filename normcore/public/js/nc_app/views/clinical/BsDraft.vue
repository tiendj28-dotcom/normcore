<template>
	<NcScreen :title="p ? title : __('Trình soạn quy trình')" :sub="sub" :state="state" :error="error" :read-only="readOnly || (!!p && !p.can_edit)" @retry="reload">
		<section v-if="!arg" class="card" style="flex:1 1 560px">
			<h2>{{ __("Bản nháp của tôi") }}</h2>
			<p class="mut">{{ __("Chọn một bản nháp để soạn, hoặc tạo mới ở Soạn quy trình mới.") }} <a href="#bs.moi">{{ __("Soạn quy trình mới") }}</a></p>
			<table class="t">
				<thead><tr><th>{{ __("Quy trình") }}</th><th>{{ __("Khoa") }}</th><th>{{ __("Sửa lần cuối") }}</th><th></th></tr></thead>
				<tbody>
					<tr v-for="d in drafts" :key="d.name">
						<td><NcName :name="d.service_name" :code="d.name" /></td><td>{{ d.department_name }}</td><td>{{ ngayGio(d.modified) }}</td>
						<td><a class="b" :href="'#bs.soan/' + encodeURIComponent(d.name)">{{ __("Soạn") }}</a></td>
					</tr>
					<tr v-if="!drafts.length"><td colspan="4" class="mut">{{ __("Bạn chưa có bản nháp nào.") }}</td></tr>
				</tbody>
			</table>
		</section>
		<template v-else-if="p">
			<section class="card" style="flex:2 1 560px">
				<div v-if="note" class="note e" role="alert"><ul><li v-for="(l, i) in note.split('\n')" :key="i">{{ l }}</li></ul></div>
				<div v-if="review && review.last_return && p.workflow_state === 'Nháp'" class="note w">
					<strong>{{ __("Bị trả lại ở cấp {0}", [review.last_return.level]) }}</strong>
					<p>{{ review.last_return.by_name || review.last_return.by }} · {{ ngayGio(review.last_return.at) }}</p>
					<p class="pre">{{ review.last_return.reason || "—" }}</p>
					<p v-if="review.returns.length > 1" class="mut">{{ __("Các lần trả lại trước: {0}", [review.returns.length - 1]) }}</p>
					<ul v-if="review.returns.length > 1"><li v-for="(r, i) in review.returns.slice(0, -1)" :key="i">{{ r.level }} · {{ ngayGio(r.at) }} · {{ r.reason || "—" }}</li></ul>
				</div>
				<div v-for="s in textSections" :key="s.key">
					<h2>{{ s.title }}</h2>
					<textarea v-if="p.can_edit && !readOnly" v-model="draft[s.key]" rows="3" :aria-label="s.title"></textarea>
					<p v-if="p.can_edit && !readOnly && hasHtml(s.value)" class="mut">{{ __("Phần này có định dạng từ trang quản trị; lưu ở đây sẽ chuyển thành chữ thuần.") }}</p>
					<div v-else-if="p.sections_html && p.sections_html[s.key]" class="rich" v-html="p.sections_html[s.key]"></div>
					<p v-else class="pre">—</p>
				</div>
				<div v-if="p.can_edit && !readOnly"><button type="button" class="b" :disabled="busy" @click="saveText">{{ __("Lưu các phần") }}</button></div>
				<h2>{{ __("Các bước tiến hành") }}</h2>
				<table class="t">
					<thead><tr><th>{{ __("Mã") }}</th><th>{{ __("Tên bước") }}</th><th>{{ __("Mô tả") }}</th><th>{{ __("Nguồn lực") }}</th><th></th></tr></thead>
					<tbody v-for="g in groups" :key="g.phase">
						<tr class="grp"><th colspan="5">{{ g.phase }}</th></tr>
						<template v-for="(st, i) in g.steps" :key="st.step_id">
							<tr v-if="editing !== st.step_id">
								<td class="mut">{{ st.step_id }}</td><td>{{ st.step_title }}</td><td>{{ st.description }}</td>
								<td><span v-if="!resCount[st.step_id]" class="tag w">{{ __("Chưa có nguồn lực") }}</span><span v-else>{{ resCount[st.step_id] }}</span></td>
								<td v-if="p.can_edit && !readOnly" class="num">
									<button type="button" class="b" :disabled="busy" @click="startEdit(st)">{{ __("Sửa") }}</button>
									<button type="button" class="b" :disabled="busy || i === 0" :aria-label="__('Đưa bước {0} lên', [st.step_id])" @click="move(g, i, -1)">↑</button>
									<button type="button" class="b" :disabled="busy || i === g.steps.length - 1" :aria-label="__('Đưa bước {0} xuống', [st.step_id])" @click="move(g, i, 1)">↓</button>
									<button type="button" class="b" :disabled="busy" @click="delStep(st)">{{ __("Xóa") }}</button>
								</td>
								<td v-else></td>
							</tr>
							<tr v-else>
								<td class="mut">{{ st.step_id }}</td>
								<td colspan="4">
									<form class="form-grid" @submit.prevent="saveEdit(st)">
										<label>{{ __("Giai đoạn") }} <select v-model="edit.phase"><option v-for="ph in PHASES" :key="ph" :value="ph">{{ ph }}</option></select></label>
										<label style="grid-column:1/-1">{{ __("Tên bước") }} * <input v-model="edit.title" type="text" /></label>
										<label style="grid-column:1/-1">{{ __("Mô tả") }} * <textarea v-model="edit.desc" rows="4"></textarea></label>
										<div class="bs">
											<button type="button" class="b" @click="editing = ''">{{ __("Hủy") }}</button>
											<button type="submit" class="b p" :disabled="busy || !edit.title.trim() || !edit.desc.trim()">{{ __("Lưu bước") }}</button>
										</div>
									</form>
								</td>
							</tr>
						</template>
					</tbody>
					<tbody v-if="!p.steps.length"><tr><td colspan="5" class="mut">{{ __("Chưa có bước nào.") }}</td></tr></tbody>
				</table>
				<form v-if="p.can_edit && !readOnly" class="form-grid" @submit.prevent="addStep">
					<label>{{ __("Giai đoạn") }} <select v-model="nstep.phase"><option v-for="ph in PHASES" :key="ph" :value="ph">{{ ph }}</option></select></label>
					<label style="grid-column:1/-1">{{ __("Tên bước") }} * <input v-model="nstep.title" type="text" /></label>
					<label style="grid-column:1/-1">{{ __("Mô tả") }} * <textarea v-model="nstep.desc" rows="4"></textarea></label>
					<div class="bs">
						<span v-if="missingNew" class="mut">{{ __("Còn thiếu: {0}", [missingNew]) }}</span>
						<button type="submit" class="b" :disabled="busy || !!missingNew">{{ __("Thêm bước") }}</button>
					</div>
				</form>
			</section>
			<section class="card" style="flex:1 1 280px">
				<h2>{{ __("Trạng thái") }}</h2>
				<p><span class="tag" :class="p.workflow_state === 'Đã ban hành' ? 'p' : ''">{{ p.workflow_state }}</span> · v{{ p.version_no }}</p>
				<p class="mut">{{ p.name }}</p>
				<p v-if="p.doctor_request" class="mut">{{ __("Yêu cầu") }}: {{ p.doctor_request }}</p>
			</section>
		</template>
		<template v-if="arg" #act>
			<div v-if="submitErrors.length" ref="errBox" class="note e" role="alert">
				<strong>{{ __("Chưa gửi trưởng khoa được:") }}</strong>
				<ul><li v-for="(e, i) in submitErrors" :key="i">{{ e }}</li></ul>
			</div>
			<p>{{ p && p.can_edit ? __("Gửi trưởng khoa khi đã đủ các bước.") : __("Quy trình không còn sửa được.") }}</p>
			<div class="bs"><button type="button" class="b p" :disabled="busy || !p || !p.can_edit || submitErrors.length > 0" @click="submit">{{ __("Gửi trưởng khoa") }}</button>
				<button v-if="submitErrors.length" type="button" class="b" @click="submitErrors = []">{{ __("Kiểm tra lại") }}</button></div>
		</template>
		<NcConfirm v-if="confirm" :title="__('Gửi trưởng khoa duyệt')" :ok-label="__('Gửi trưởng khoa')" :identity="confirm.identity" :consequence="__('Quy trình chuyển sang Chờ trưởng khoa duyệt. Bạn không sửa được cho tới khi được trả lại.')" :warnings="confirm.warnings" :busy="busy" :error="confirmError" @close="confirm = null" @ok="doSubmit" />
	</NcScreen>
</template>

<script>
import { computed, nextTick, reactive, ref, watch } from "vue";
import NcScreen from "../../components/NcScreen.vue";
import NcConfirm from "../../components/NcConfirm.vue";
import NcName from "../../components/NcName.vue";
import { call, getList } from "../../api.js";
import { useLoad, toast } from "../../load.js";
import { __ } from "../../i18n.js";
import { ngayGio } from "../../format.js";

const PHASES = ["Chuẩn bị", "Thực hiện", "Theo dõi", "Kết thúc"];

// bs.soan (SCR-DSK-009), mức tối thiểu: lưu 7 phần, thêm/xóa bước, Gửi trưởng khoa. Nguồn lực, trích dẫn, AI: chưa làm.
export default {
	name: "BsDraft",
	components: { NcScreen, NcConfirm, NcName },
	props: { arg: { type: String, default: "" }, readOnly: Boolean },
	setup(props) {
		const { state, data, error, reload: hardReload } = useLoad(() => (props.arg ? call("normcore.api.procedure.get_procedure", { name: props.arg }) : myDrafts()));
		async function myDrafts() {
			const user = (window.nc_boot.boot || {}).user;
			const rows = await getList("NC Clinical Procedure", { workflow_state: "Nháp", owner: user }, ["name", "technical_service", "department", "modified"], { order_by: "modified desc" });
			const names = async (doctype, field, codes) => {
				if (!codes.length) return {};
				const found = await getList(doctype, { name: ["in", codes] }, ["name", field]);
				return Object.fromEntries(found.map((x) => [x.name, x[field]]));
			};
			const sv = await names("NC Technical Service", "service_name", [...new Set(rows.map((r) => r.technical_service))]);
			const dp = await names("NC Department", "department_name", [...new Set(rows.map((r) => r.department))]);
			return { drafts: rows.map((r) => ({ ...r, service_name: sv[r.technical_service], department_name: dp[r.department] })) };
		}
		const draft = reactive({});
		const p = computed(() => (props.arg ? data.value : null));
		const drafts = computed(() => (!props.arg && data.value ? data.value.drafts : []));
		// Phần có HTML từ trang quản trị: ô nhập hiện chữ thuần, giữ xuống dòng (ASM-NORM115-11).
		const plain = (v) => {
			if (!/<[a-z][\s\S]*>/i.test(v || "")) return v || "";
			const doc = new DOMParser().parseFromString(String(v).replace(/<br\s*\/?>|<\/p>|<\/div>|<\/li>/gi, "\n"), "text/html");
			doc.querySelectorAll("script,style").forEach((n) => n.remove());
			return (doc.body.textContent || "").replace(/\n{3,}/g, "\n\n").trim();
		};
		const original = {};
		watch(p, (v) => v && v.sections.forEach((s) => s.key !== "steps" && ((original[s.key] = plain(s.value)), (draft[s.key] = original[s.key]))), { immediate: true });
		// Làm mới nhẹ: thay dữ liệu tại chỗ, không về trạng thái "đang tải", giữ vị trí cuộn (NORM-115 nguyên tắc 5).
		const reload = hardReload;
		async function refresh() {
			if (props.arg) data.value = await call("normcore.api.procedure.get_procedure", { name: props.arg });
		}
		const busy = ref(false);
		const review = ref(null);
		watch(p, async (v) => {
			if (v && v.workflow_state === "Nháp") {
				try {
					review.value = await call("normcore.api.procedure_workflow.get_review", { procedure: props.arg });
				} catch (e) {
					review.value = null;
				}
			} else review.value = null;
		}, { immediate: true });
		const hasHtml = (v) => /<[a-z][\s\S]*>/i.test(v || "");
		const editing = ref("");
		const edit = reactive({ phase: "Thực hiện", title: "", desc: "" });
		const submitErrors = ref([]);
		const errBox = ref(null);
		const confirm = ref(null);
		const confirmError = ref("");
		const note = ref("");
		const nstep = reactive({ phase: "Thực hiện", title: "", desc: "" });
		async function run(fn, done) {
			busy.value = true;
			note.value = "";
			try {
				await fn();
				if (done) toast(done);
				await refresh();
			} catch (e) {
				note.value = e.message;
			} finally {
				busy.value = false;
			}
		}
		const groups = computed(() => {
			const steps = p.value ? p.value.steps : [];
			return PHASES.map((phase) => ({ phase, steps: steps.filter((x) => x.phase === phase) })).filter((g) => g.steps.length);
		});
		const resCount = computed(() => {
			const out = {};
			((p.value && p.value.resources) || []).forEach((r) => (out[r.step_id] = (out[r.step_id] || 0) + 1));
			return out;
		});
		const missingNew = computed(() => [!nstep.title.trim() && __("tên bước"), !nstep.desc.trim() && __("mô tả")].filter(Boolean).join(", "));
		function startEdit(st) {
			editing.value = st.step_id;
			Object.assign(edit, { phase: st.phase, title: st.step_title, desc: st.description });
		}
		function move(g, i, delta) {
			const ids = p.value.steps.map((x) => x.step_id);
			const a = ids.indexOf(g.steps[i].step_id);
			const b = ids.indexOf(g.steps[i + delta].step_id);
			[ids[a], ids[b]] = [ids[b], ids[a]];
			return run(() => call("normcore.api.procedure.reorder_steps", { procedure: props.arg, order: JSON.stringify(ids) }), __("Đã đổi thứ tự bước"));
		}
		async function submit() {
			busy.value = true;
			note.value = "";
			try {
				const chk = await call("normcore.api.procedure_workflow.get_submit_check", { procedure: props.arg });
				if (chk.errors.length) {
					submitErrors.value = chk.errors;
					await nextTick();
					if (errBox.value && errBox.value.scrollIntoView) errBox.value.scrollIntoView({ block: "center" });
					return;
				}
				submitErrors.value = [];
				const w = chk.warnings;
				const warnings = [];
				if (w.empty_sections.length) warnings.push(__("{0} phần văn bản còn trống: {1}", [w.empty_sections.length, w.empty_sections.map((x) => x.label).join(", ")]));
				if (w.steps_without_resources.length) warnings.push(__("{0} bước chưa có nguồn lực: {1}", [w.steps_without_resources.length, w.steps_without_resources.map((x) => x.step_id).join(", ")]));
				const id = chk.identity;
				confirm.value = { warnings, identity: { name: id.service_name || id.service, code: id.name, sub: [id.department_name, "v" + id.version_no].filter(Boolean).join(" · ") } };
			} catch (e) {
				note.value = e.message;
			} finally {
				busy.value = false;
			}
		}
		async function doSubmit() {
			busy.value = true;
			confirmError.value = "";
			try {
				await call("normcore.api.procedure_workflow.apply_action", { procedure: props.arg, action: "Gửi duyệt" });
				const id = confirm.value.identity;
				confirm.value = null;
				toast(__("Đã gửi trưởng khoa: {0} · {1}", [id.name, id.code]));
				await refresh();
			} catch (e) {
				confirmError.value = (e.messages && e.messages.join(" · ")) || e.message;
			} finally {
				busy.value = false;
			}
		}
		const proc = () => props.arg;
		return {
			drafts, review, hasHtml, ngayGio, state, error, reload, p, draft, busy, note, nstep, PHASES, groups, resCount, missingNew, editing, edit, startEdit, move,
			submitErrors, errBox, confirm, confirmError, doSubmit,
			textSections: computed(() => (p.value ? p.value.sections.filter((s) => s.key !== "steps") : [])),
			title: computed(() => (p.value ? p.value.service_name || p.value.name : "")),
			sub: computed(() => (p.value ? [p.value.name, p.value.department_name, "v" + p.value.version_no, p.value.workflow_state].filter(Boolean).join(" · ") : "")),
			saveText: () => run(() => call("normcore.api.procedure.save_sections", { procedure: proc(), sections: Object.fromEntries(Object.entries(draft).filter(([k, v]) => v !== original[k])) }), __("Đã lưu các phần")),
			addStep: () => run(async () => {
				await call("normcore.api.procedure.add_step", { procedure: proc(), phase: nstep.phase, step_title: nstep.title, description: nstep.desc });
				nstep.title = nstep.desc = "";
			}, __("Đã thêm bước")),
			saveEdit: (st) => run(async () => {
				await call("normcore.api.procedure.update_step", { procedure: proc(), step_id: st.step_id, phase: edit.phase, step_title: edit.title, description: edit.desc });
				editing.value = "";
			}, __("Đã lưu bước {0}", [st.step_id])),
			delStep: (st) => run(() => call("normcore.api.procedure.delete_step", { procedure: proc(), step_id: st.step_id }), __("Đã xóa bước {0}", [st.step_id])),
			submit,
			__,
		};
	},
};
</script>
