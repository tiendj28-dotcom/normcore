<template>
	<NcScreen :title="title" :sub="sub" :state="state" :error="error" :read-only="readOnly" @retry="reload">
		<section v-if="!arg" class="card" style="flex:1 1 560px">
			<h2>{{ __("Chọn bộ định mức") }}</h2>
			<div class="tbar">
				<label>{{ __("Tìm") }}<input v-model="q" type="search" :placeholder="__('Tên dịch vụ, khoa hoặc mã')" /></label>
				<label>{{ __("Trạng thái") }}<select v-model="fState"><option value="">{{ __("Tất cả") }}</option><option v-for="s in STATES" :key="s" :value="s">{{ s }}</option></select></label>
			</div>
			<div class="tw">
				<table class="t">
					<thead><tr><th>{{ __("Dịch vụ") }}</th><th>{{ __("Khoa") }}</th><th v-if="screen === 'xn.dm'">{{ __("Hệ thống") }}</th><th class="num">{{ __("Phiên bản") }}</th><th>{{ __("Trạng thái") }}</th><th></th></tr></thead>
					<tbody>
						<tr v-for="r in page" :key="r.name"><td><NcName :name="r.technical_service_label" :code="r.name" /></td><td>{{ r.department_label || r.department }}</td><td v-if="screen === 'xn.dm'">{{ r.test_system || "—" }}</td><td class="num">{{ r.version_no }}</td><td><span class="tag" :class="r.status === 'Đã khóa' ? 'p' : ''">{{ r.status }}</span></td>
							<td><a class="b s" :href="'#' + screen + '/' + encodeURIComponent(r.name)">{{ __("Mở") }}</a></td></tr>
						<tr v-if="!list.length"><td :colspan="screen === 'xn.dm' ? 6 : 5" class="mut">{{ __("Không có bộ định mức nào.") }}</td></tr>
					</tbody>
				</table>
			</div>
			<NcPager :start="start" :total="list.length" @go="start = $event" />
		</section>
		<section v-if="!arg && !readOnly && !confirmMode" class="card" style="flex:1 1 320px">
			<h2>{{ __("Tạo bộ định mức") }}</h2>
			<p class="mut">{{ __("Lấy bước và nguồn lực từ quy trình đã ban hành.") }}</p>
			<NcPicker v-model="nw.procedure" :fetcher="findProcedure" :label="__('Quy trình đã ban hành')" required />
			<label v-if="nw.opt && nw.opt.test_systems.length">{{ __("Hệ thống xét nghiệm") }} *
				<select v-model="nw.system"><option value="">—</option><option v-for="s in nw.opt.test_systems" :key="s.name" :value="s.name">{{ s.name }}{{ s.open_set ? " · " + __("đang soạn {0}", [s.open_set]) : "" }}</option></select></label>
			<p v-if="nw.opt && nw.opt.template" class="mut">{{ __("Sẽ áp mẫu định mức {0}.", [nw.opt.template]) }}</p>
			<p v-if="note" class="note e" role="alert">{{ note }}</p>
			<button type="button" class="b p" :disabled="busy || !nw.opt || (nw.opt.required && !nw.system)" @click="create">{{ __("Tạo bộ định mức") }}</button>
		</section>
		<section v-else-if="d" class="card" style="flex:1 1 100%">
			<h2><NcName :name="d.doc.technical_service_name" :code="d.doc.name" /> <span class="tag" :class="d.doc.status === 'Đã khóa' ? 'p' : ''">{{ d.doc.status }}</span></h2>
			<p class="mut">{{ d.doc.department_name || d.doc.department }} · v{{ d.doc.version_no }}<template v-if="d.doc.test_system_label"> · {{ d.doc.test_system_label }}</template></p>
			<p>{{ __("Tổng chi phí tạm tính") }}: <b>{{ dg(d.summary.total) }}</b>
				<span v-if="d.missing_price_count" class="tag w">{{ __("Chưa gồm {0} dòng thiếu đơn giá", [d.missing_price_count]) }}</span>
				<span v-if="d.deferred_count" class="tag">{{ __("Chưa gồm {0} dòng tính ở lần tính giá", [d.deferred_count]) }}</span></p>
			<p v-if="d.doc.test_system">{{ __("Hệ số k") }}: <b v-if="d.k_factor">{{ nk(d.k_factor.value) }}</b><span v-if="d.k_factor" class="mut"> · {{ d.k_factor.estimated ? __("ước tính") : __("theo số thực") }} · {{ d.k_factor.costing_run }}</span><span v-else class="mut">{{ __("có sau lần tính giá đầu tiên") }}</span></p>
			<div v-if="canEdit && d.meta.is_paraclinical" class="form-grid">
				<label>{{ __("Số xét nghiệm bình quân trên một ống mẫu") }}<input type="text" inputmode="decimal" :value="show(d.doc.tests_per_tube)" @change="saveHead($event.target.value)" /></label>
			</div>
			<div class="acts">
				<button type="button" class="b s" :disabled="busy" @click="file('normcore.api.norm.export_norm_set', { name: arg })">{{ __("Tải Excel") }}</button>
				<button v-if="d.doc.status === 'Đã khóa'" type="button" class="b s" :disabled="busy" @click="file('normcore.api.export.export_file', { file_type: 'norm_set_pdf', norm_set: arg })">{{ __("Tải PDF") }}</button>
				<a v-if="canEdit" class="b s" :href="'#' + (screen === 'xn.dm' ? 'dd.kq' : 'bs.kq')">{{ __("Áp kết quả bấm giờ") }}</a>
			</div>
			<p v-if="d.doc.needs_update" class="note w"><b>{{ __("Cần cập nhật theo quy trình mới.") }}</b> <span class="pre">{{ d.doc.step_change_note }}</span></p>
			<p v-if="note" class="note e pre" role="alert">{{ note }}</p>
			<p v-for="w in d.warnings" :key="w.code || w" class="note w">{{ w.message || w }}</p>
			<p v-for="b in d.set_blockers" :key="b" class="note w">{{ b }}</p>
			<div v-if="canConfirm && d.confirmable.length" class="bs">
				<button type="button" class="b" :disabled="busy || !picked.length" @click="confirmLines(picked)">{{ __("Xác nhận các dòng đã chọn ({0})", [picked.length]) }}</button>
				<button type="button" class="b" :disabled="busy" @click="confirmLines(d.confirmable)">{{ __("Xác nhận tất cả ({0})", [d.confirmable.length]) }}</button>
				<span v-if="progress" class="mut" role="status">{{ progress }}</span>
			</div>
			<div v-for="g in d.groups" :key="g.step_id || g.title">
				<h3>{{ g.title }} <small v-if="g.step_id" class="mut">{{ g.step_id }}</small> <span class="mut">· {{ g.total == null ? "—" : dg(g.total) }}</span></h3>
				<div class="tw"><table class="t">
					<thead><tr><th>{{ __("Nguồn lực") }}</th><th class="num">{{ __("Định mức") }}</th><th class="num">{{ __("Hao hụt (%)") }}</th><th class="num">{{ __("Đơn giá") }}</th><th class="num">{{ __("Thành tiền") }}</th><th>{{ __("Xác nhận") }}</th><th v-if="canEdit"></th></tr></thead>
					<tbody>
						<template v-for="l in g.lines" :key="l.line_id">
							<tr :class="{ wa: l.no_price }">
								<td><label v-if="canConfirm && d.confirmable.includes(l.line_id)"><input v-model="picked" type="checkbox" :value="l.line_id" :aria-label="__('Chọn dòng {0}', [l.line_id])" /> <NcName v-bind="res(l)" /></label><NcName v-else v-bind="res(l)" />
									<small>{{ LABEL[l.component] }}<template v-if="l.component === 'LABOR' && l.headcount > 1"> · {{ __("{0} người", [l.headcount]) }}</template><template v-if="l.excluded"> · {{ __("Loại trừ") }}: {{ l.exclude_reason }}</template><template v-if="l.ai_suggested"> · {{ __("Đề xuất AI") }}</template></small></td>
								<td class="num">{{ n2(l.applied_qty) }} {{ l.uom }}</td>
								<td class="num">{{ l.wastage_rate ? n2(l.wastage_rate) : "—" }}</td>
								<td class="num"><span v-if="l.no_price" class="tag w">{{ __("Chưa có đơn giá") }}</span><template v-else>{{ rate(l) }}</template></td>
								<td class="num">{{ l.cost.amount != null ? dg(l.cost.amount) : l.cost.deferred ? __("Tính ở lần tính giá") : "—" }}</td>
								<td class="nw">
									<span v-if="l.confirmed_by" class="tag p">{{ __("Đã xác nhận") }}</span>
									<button v-else-if="canConfirm && d.confirmable.includes(l.line_id)" type="button" class="b s" :disabled="busy" @click="confirmLines([l.line_id])">{{ __("Xác nhận dòng") }}</button>
									<span v-else class="tag">{{ blockerOf(l) }}</span>
								</td>
								<td v-if="canEdit" class="nw"><div class="acts">
									<button type="button" class="b s" :disabled="busy" @click="openForm(g, l)">{{ __("Sửa") }}</button>
									<button v-if="!l.procedure_resource_row || l.step_removed" type="button" class="b s" :disabled="busy" @click="deleting = l">{{ __("Xóa") }}</button></div></td>
							</tr>
							<tr v-if="form && form.line === l"><td :colspan="7"><NormLineForm :norm-set="arg" :line="l" :options="d.options" :cap="Number(d.wastage_cap) || 0" :paraclinical="d.meta.is_paraclinical" :busy="busy" :error="formError" @save="saveLine" @cancel="form = null" /></td></tr>
						</template>
						<tr v-if="!g.lines.length"><td :colspan="7" class="mut">{{ __("Chưa có dòng nguồn lực.") }}</td></tr>
					</tbody>
				</table></div>
				<div v-if="form && !form.line && form.group === g" class="card"><NormLineForm :norm-set="arg" :options="d.options" :cap="Number(d.wastage_cap) || 0" :paraclinical="d.meta.is_paraclinical" :busy="busy" :error="formError" @save="saveLine" @cancel="form = null" /></div>
				<button v-else-if="canEdit && !g.removed" type="button" class="b s" :disabled="busy" @click="openForm(g, null)">{{ __("Thêm dòng") }}</button>
			</div>
		</section>
		<LinkAi v-if="d && !confirmMode" :key="'l' + arg" :norm-set="arg" :read-only="readOnly" @changed="refresh" />
		<ClsNormAi v-if="d && d.doc.test_system && !confirmMode" :key="'c' + arg" :name="d.doc.test_system" :read-only="readOnly" @changed="refresh" />
		<NcConfirm v-if="deleting" :title="__('Xóa dòng định mức')" :ok-label="__('Xóa')" :identity="{ name: res(deleting).name, code: deleting.line_id }" :consequence="__('Dòng bị xóa khỏi bộ định mức; mã dòng không dùng lại.')" :busy="busy" @close="deleting = null" @ok="removeLine" />
		<NcConfirm v-if="dup" :title="__('Dòng trùng nguồn lực')" :ok-label="__('Vẫn lưu')" :consequence="__('Bước này đã có dòng cùng nguồn lực: {0}. Vẫn lưu dòng này?', [dup.lines])" :busy="busy" @close="dup = null" @ok="saveLine(dup.values, true)" />
		<NcConfirm v-if="confirm" :title="__('Xác nhận chuyên môn')" :ok-label="__('Xác nhận chuyên môn')" :identity="confirm.identity" :consequence="__('Bộ định mức chuyển cho Tài chính khóa. Khoa không sửa được nữa.')" :warnings="confirm.warnings" :busy="busy" :error="confirmError" @close="confirm = null" @ok="doConfirmSet" />
		<NcConfirm v-if="copying" :title="__('Chép sang hệ thống khác')" :ok-label="__('Chép')" :identity="{ name: d.doc.technical_service_name, code: d.doc.name }" :consequence="__('Tạo bộ định mức Nháp mới cho hệ thống được chọn; mọi dòng phải xác nhận lại.')" :valid="!!copyTo" :busy="busy" :error="confirmError" @close="copying = false" @ok="doCopy">
			<label>{{ __("Hệ thống xét nghiệm") }} *<select v-model="copyTo"><option value="">—</option><option v-for="s in d.meta.other_test_systems" :key="s.name" :value="s.name">{{ s.name }}</option></select></label>
		</NcConfirm>
		<template v-if="arg" #act>
			<p>{{ hint }}</p>
			<div class="bs">
				<a class="b" :href="'#' + screen">{{ __("Đổi bộ định mức") }}</a>
				<button v-if="has('copy_norm_set') && !confirmMode" type="button" class="b" :disabled="busy" @click="((copying = true), (copyTo = ''), (confirmError = ''))">{{ __("Chép sang hệ thống khác") }}</button>
				<button v-if="has('new_version') && !confirmMode" type="button" class="b" :disabled="busy" @click="newVersion">{{ __("Tạo phiên bản mới") }}</button>
				<button v-if="canConfirm" type="button" class="b p" :disabled="busy || d.blockers.length > 0 || d.set_blockers.length > 0" @click="confirmSet">{{ __("Xác nhận chuyên môn") }}</button>
			</div>
		</template>
	</NcScreen>
</template>

<script>
import { computed, reactive, ref, watch } from "vue";
import NcScreen from "../../components/NcScreen.vue";
import NcConfirm from "../../components/NcConfirm.vue";
import NcName from "../../components/NcName.vue";
import NcPager from "../../components/NcPager.vue";
import NcPicker from "../../components/NcPicker.vue";
import LinkAi from "./LinkAi.vue";
import ClsNormAi from "./ClsNormAi.vue";
import { download } from "../../upload.js";
import NormLineForm from "../../components/NormLineForm.vue";
import { COMPONENT_LABEL } from "../../names.js";
import { lockWarningLines } from "../../warnings.js";
import { call, getList } from "../../api.js";
import { useLoad, toast, toastNext } from "../../load.js";
import { withNames } from "../../names.js";
import { dg, n2, nk, num } from "../../format.js";
import { __ } from "../../i18n.js";

const STATES = ["Nháp", "Đã xác nhận chuyên môn", "Đã khóa", "Đã thay thế"];
// bs.dm, tk.dm, xn.dm (SCR-DSK-013, 014): đọc norm_view.get_norm_view; ghi qua norm.save_line, delete_line, save_head,
// confirm_line, confirm_set, create_norm_set, copy_norm_set, new_version. Tiền tạm tính lấy nguyên từ API; client không nhân, không cộng.
export default {
	name: "NormSet",
	components: { NcScreen, NcConfirm, NcName, NcPager, NcPicker, NormLineForm, LinkAi, ClsNormAi },
	props: { arg: { type: String, default: "" }, screen: { type: String, default: "bs.dm" }, readOnly: Boolean, confirmMode: Boolean },
	setup(props) {
		const view = () => call("normcore.api.norm_view.get_norm_view", { norm_set: props.arg });
		const { state, data, error, reload, refresh } = useLoad(async () => {
			if (props.arg) return view();
			const filters = props.screen === "xn.dm" ? { test_system: ["is", "set"] } : null;
			const rows = await getList("NC Norm Set", filters, ["name", "technical_service", "department", "status", "version_no", "test_system"], { order_by: "modified desc", limit_page_length: 0 });
			return withNames(rows, ["technical_service", "department"]);
		});
		const busy = ref(false);
		const note = ref("");
		const progress = ref("");
		const picked = ref([]);
		const confirm = ref(null);
		const confirmError = ref("");
		const form = ref(null);
		const formError = ref("");
		const deleting = ref(null);
		const dup = ref(null);
		const copying = ref(false);
		const copyTo = ref("");
		const d = computed(() => (props.arg ? data.value : null));
		const draft = computed(() => !!d.value && d.value.doc.status === "Nháp");
		const has = (a) => !!d.value && !props.readOnly && d.value.actions.includes(a);
		// Danh sách
		const q = ref("");
		const fState = ref(props.confirmMode ? "Nháp" : "");
		const start = ref(0);
		watch([q, fState], () => (start.value = 0));
		const list = computed(() => {
			if (props.arg || !data.value) return [];
			const t = q.value.trim().toLowerCase();
			return data.value.filter((r) => (!fState.value || r.status === fState.value) && (!t || [r.name, r.technical_service, r.technical_service_label, r.department, r.department_label].join(" ").toLowerCase().includes(t)));
		});
		// Tạo bộ
		const nw = reactive({ procedure: "", system: "", opt: null });
		watch(() => nw.procedure, async (v) => {
			nw.opt = null;
			nw.system = note.value = "";
			if (!v) return;
			try {
				nw.opt = await call("normcore.api.norm.create_options", { procedure: v });
			} catch (e) {
				note.value = e.message;
			}
		});
		async function findProcedure(txt) {
			const like = "%" + txt + "%";
			let or = null;
			if (txt) {
				const sv = await getList("NC Technical Service", { service_name: ["like", like] }, ["name"], { limit_page_length: 100 });
				or = [["name", "like", like], ...(sv.length ? [["technical_service", "in", sv.map((x) => x.name)]] : [])];
			}
			const rows = await getList("NC Clinical Procedure", { workflow_state: "Đã ban hành" }, ["name", "technical_service"], { or_filters: or, limit_page_length: 20, order_by: "modified desc" });
			return (await withNames(rows, ["technical_service"])).map((r) => ({ name: r.name, title: r.technical_service_label }));
		}
		async function run(fn, done, errRef) {
			busy.value = true;
			(errRef || note).value = "";
			try {
				const out = await fn();
				if (done) toast(done);
				return out === undefined ? true : out;
			} catch (e) {
				(errRef || note).value = e.message;
				return false;
			} finally {
				busy.value = false;
			}
		}
		const open = (name, msg) => {
			toastNext(msg);
			location.hash = "#" + props.screen + "/" + encodeURIComponent(name);
		};
		const what = () => d.value.doc.technical_service_name + " · " + d.value.doc.name;
		// Xác nhận lần lượt từng dòng qua API sẵn có; dừng ở dòng lỗi đầu tiên và báo dòng nào (C5).
		async function confirmLines(ids) {
			busy.value = true;
			note.value = "";
			let done = 0;
			try {
				for (const id of ids) {
					progress.value = __("Đang xác nhận {0}/{1}", [done + 1, ids.length]);
					await call("normcore.api.norm.confirm_line", { norm_set: props.arg, line_id: id });
					done++;
				}
				toast(__("Đã xác nhận {0} dòng: {1}", [done, what()]));
			} catch (e) {
				note.value = __("Đã xác nhận {0} dòng, dừng ở dòng {1}: {2}", [done, ids[done], e.message]);
			}
			picked.value = [];
			progress.value = "";
			await refresh();
			busy.value = false;
		}
		async function saveLine(values, allow) {
			const target = form.value;
			const v = { ...values };
			if (!target.line) Object.assign(v, target.group.step_id ? { step_id: target.group.step_id, service_level: 0 } : { service_level: 1 });
			const out = await run(() => call("normcore.api.norm.save_line", { norm_set: props.arg, line_id: target.line ? target.line.line_id : null, values: v, allow_duplicate: allow ? 1 : 0 }), "", formError);
			if (!out) return void (dup.value = null);
			if (out.saved === false) return void (dup.value = { values, lines: out.duplicates.map((x) => x.line_id).join(", ") });
			dup.value = form.value = null;
			toast(__("Đã lưu dòng định mức: {0}", [what()]));
			await refresh();
		}
		return {
			refresh, file: (method, args) => run(() => download(method, args)),
			state, error, reload, d, busy, note, progress, picked, confirm, confirmError, form, formError, deleting, dup, copying, copyTo, has, q, fState, start, list, nw, findProcedure, STATES,
			LABEL: COMPONENT_LABEL,
			page: computed(() => list.value.slice(start.value, start.value + 50)),
			canEdit: computed(() => has("save_line") && !props.confirmMode),
			canConfirm: computed(() => draft.value && has("confirm_line") && props.confirmMode),
			title: computed(() => (d.value ? __("Bộ định mức kinh tế kỹ thuật · {0}", [d.value.doc.technical_service_name]) : props.confirmMode ? __("Xác nhận định mức kinh tế kỹ thuật") : __("Định mức kinh tế kỹ thuật"))),
			sub: computed(() => (d.value ? [d.value.doc.name, d.value.doc.department_name].filter(Boolean).join(" · ") : props.confirmMode ? __("Xác nhận từng dòng rồi xác nhận chuyên môn cả bộ.") : __("Sửa định mức từng dòng ở bộ Nháp."))),
			hint: computed(() => {
				if (!d.value) return "";
				const st = d.value.doc.status;
				if (st === "Đã xác nhận chuyên môn") return __("Đã xác nhận chuyên môn — chờ Tài chính khóa.");
				if (st !== "Nháp") return __("Bộ định mức {0}.", [st.toLowerCase()]);
				if (d.value.unconfirmed_count) return __("Còn {0} dòng chưa xác nhận.", [d.value.unconfirmed_count]);
				return d.value.blockers.length || d.value.set_blockers.length ? __("Còn điều kiện chưa đủ, xem cảnh báo phía trên.") : __("Bộ định mức đủ điều kiện xác nhận chuyên môn.");
			}),
			res: (l) => ({ name: String(l.resource_label || "").replace(l.resource + " — ", "") || __("Chưa liên kết danh mục"), code: l.resource || "" }),
			// Đơn giá kèm đơn vị (C4): "63.381 đ/giờ", "950.000 đ ÷ 400 lần dùng"
			rate: (l) => (l.cost.rate == null ? "—" : l.divided_by ? __("{0} ÷ {1} lần dùng", [dg(l.cost.rate), l.divided_by]) : l.unit ? dg(l.cost.rate) + "/" + l.unit : dg(l.cost.rate)),
			blockerOf: (l) => {
				const b = (d.value.blockers || []).find((x) => x.line_id === l.line_id);
				return b ? b.reasons.join(", ") : __("Chưa xác nhận");
			},
			show: (v) => (v ? n2(v) : ""),
			openForm: (group, line) => ((formError.value = ""), (form.value = { group, line })),
			saveLine, confirmLines,
			saveHead: async (v) => (await run(() => call("normcore.api.norm.save_head", { norm_set: props.arg, values: { tests_per_tube: num(v) || 0 } }), __("Đã lưu số xét nghiệm trên một ống mẫu"))) && refresh(),
			removeLine: async () => {
				const l = deleting.value;
				await run(() => call("normcore.api.norm.delete_line", { norm_set: props.arg, line_id: l.line_id }), __("Đã xóa dòng {0}: {1}", [l.line_id, what()]));
				deleting.value = null;
				await refresh();
			},
			confirmSet: async () => {
				confirmError.value = "";
				const w = await run(() => call("normcore.api.norm_warnings.get_lock_warnings", { norm_set: props.arg }));
				const doc = d.value.doc;
				if (w) confirm.value = { warnings: lockWarningLines(w), identity: { name: doc.technical_service_name, code: doc.name, sub: [doc.department_name || doc.department, "v" + doc.version_no].join(" · ") } };
			},
			doConfirmSet: async () => {
				if (!(await run(() => call("normcore.api.norm.confirm_set", { norm_set: props.arg }), __("Đã xác nhận chuyên môn: {0}", [what()]), confirmError))) return;
				confirm.value = null;
				await refresh();
			},
			create: async () => {
				const r = await run(() => call("normcore.api.norm.create_norm_set", { procedure: nw.procedure, test_system: nw.system || null }));
				if (r) open(r.name, r.message || __("Đã tạo bộ định mức {0}", [r.name]));
			},
			newVersion: async () => {
				const r = await run(() => call("normcore.api.norm.new_version", { norm_set: props.arg }));
				if (r) open(r.name || r, __("Đã tạo phiên bản mới {0}", [r.name || r]));
			},
			doCopy: async () => {
				const r = await run(() => call("normcore.api.norm.copy_norm_set", { source: props.arg, test_system: copyTo.value }), "", confirmError);
				if (r) open(r.name || r, __("Đã chép sang {0}", [r.name || r]));
			},
			dg, n2, nk, __,
		};
	},
};
</script>
