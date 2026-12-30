<template>
	<NcScreen :title="__('Bàn so sánh giá')" :sub="__('Giá tính của từng dịch vụ so với giá tham chiếu.')" :state="state" :error="error" :read-only="readOnly" @retry="reload">
		<section class="card" style="flex:1 1 100%">
			<div class="tbar"><label>{{ __("Lần tính giá") }}<select v-model="run"><option value="">—</option><option v-for="r in runs" :key="r.name" :value="r.name">{{ r.title || r.name }} · {{ r.name }} · {{ r.status }}</option></select></label></div>
			<p v-if="note" class="note e" role="alert">{{ note }}</p>
			<p v-if="cmp && cmp.cpi && cmp.cpi.label" class="note">{{ cmp.cpi.label }}</p>
			<div v-if="cmp" class="tw">
				<table class="t">
					<thead><tr><th>{{ __("Dịch vụ") }}</th><th>{{ __("Khoa") }}</th><th class="num">{{ __("Giá tính") }}</th><th class="num">{{ __("Số cơ sở") }}</th><th class="num">{{ __("Trung vị") }}</th><th>{{ __("Vị trí trong khoảng giá") }}</th><th></th></tr></thead>
					<tbody>
						<tr v-for="r in rows" :key="r.service_cost" :class="{ on: sel === r.service_cost }">
							<td><NcName :name="r.service_name" :code="r.technical_service" /></td><td>{{ r.department_label || r.department }}</td><td class="num">{{ dg(r.calculated_price) }}</td><td class="num">{{ n0(r.count) }}</td><td class="num">{{ dg(r.median) }}</td>
							<td>
								<div v-if="r.count && r.max > r.min" class="rb" role="img" :aria-label="__('Thấp nhất {0}, trung vị {1}, cao nhất {2}, giá viện {3}', [dg(r.min), dg(r.median), dg(r.max), dg(r.calculated_price)])"><i class="ln"></i><i class="md" :style="{ left: at(r.median, r) + '%' }"></i><i class="us" :class="{ w: r.exceeds }" :style="{ left: at(r.calculated_price, r) + '%' }"></i></div>
								<small v-if="r.count" class="mut">{{ dg(r.min) }} – {{ dg(r.max) }}</small> <span :class="r.exceeds ? 'tag w' : ''">{{ comment(r) }}</span>
							</td>
							<td><button type="button" class="b s" :aria-pressed="sel === r.service_cost" @click="open(r)">{{ __("Chi tiết") }}</button></td>
						</tr>
						<tr v-if="!rows.length"><td colspan="7" class="mut">{{ __("Lần tính chưa có dịch vụ nào để so sánh.") }}</td></tr>
					</tbody>
				</table>
			</div>
			<p v-if="rows.length" class="mut sm">{{ __("Chấm tròn là giá của viện, vạch dọc là trung vị.") }}</p>
		</section>
		<section v-if="det" ref="detail" class="card" style="flex:2 1 560px" tabindex="-1">
			<h2><NcName :name="cur.service_name" :code="cur.technical_service" /></h2>
			<p>{{ comment(cur) }}</p>
			<h3>{{ __("Gợi ý điều chỉnh") }}</h3>
			<p v-if="dNote" class="note e pre" role="alert">{{ dNote }}</p>
			<p v-if="!det.suggestions.length" class="mut">{{ det.can_generate ? __("Chưa có gợi ý. Bấm Sinh gợi ý để hệ thống rà theo quy tắc.") : __("Chưa có gợi ý.") }}</p>
			<div v-for="g in det.suggestions" :key="g.name" class="sp">
				<p><span class="tag" :class="g.status === 'Mới' ? 't' : g.status === 'Từ chối' ? '' : 'p'">{{ g.status }}</span> <span v-if="g.requires_procedure_change" class="tag w">{{ __("Cần sửa quy trình") }}</span></p>
				<p>{{ g.text }}</p>
				<p class="mut">{{ __("Tác động ước tính") }}: {{ g.estimated_impact == null ? __("chưa tính được") : dg(g.estimated_impact) }}<template v-if="g.decision_reason"> · {{ __("Lý do") }}: {{ g.decision_reason }}</template><template v-if="g.change_request"> · {{ __("Yêu cầu sửa quy trình {0}", [g.change_request]) }}</template></p>
				<div v-if="g.status === 'Mới' && det.can_decide && !readOnly" class="acts"><button type="button" class="b s p" :disabled="busy" @click="ask(g, 'Chấp nhận')">{{ g.requires_procedure_change ? __("Chuyển yêu cầu sửa quy trình") : __("Chấp nhận") }}</button><button type="button" class="b s" :disabled="busy" @click="ask(g, 'Từ chối')">{{ __("Từ chối") }}</button></div>
			</div>
			<div class="bs">
				<button v-if="det.can_generate && !readOnly" type="button" class="b" :disabled="busy" @click="generate">{{ __("Sinh gợi ý") }}</button>
				<button v-if="det.can_decide && !readOnly" type="button" class="b" :disabled="busy" @click="((req = { change: '', why: '' }), (dlgError = ''))">{{ __("Đề xuất sửa quy trình") }}</button>
			</div>
		</section>
		<section v-if="det" class="card" style="flex:1 1 360px">
			<h3>{{ __("Giá tham chiếu đã dùng") }}</h3>
			<div class="tw"><table class="t"><thead><tr><th>{{ __("Cơ sở") }}</th><th class="num">{{ __("Giá") }}</th><th>{{ __("Ngày") }}</th></tr></thead>
				<tbody><tr v-for="p in det.prices" :key="p.name"><td>{{ p.facility_name || p.facility }}</td><td class="num">{{ dg(p.price) }}</td><td>{{ ngay(p.effective_date) }}</td></tr>
					<tr v-if="!det.prices.length"><td colspan="3" class="mut">{{ NONE }}</td></tr></tbody></table></div>
			<h3>{{ __("Cơ cấu giá thành") }}</h3>
			<div class="tw"><table class="t"><tbody><tr v-for="b in det.breakdown.rows" :key="b.field"><td>{{ b.label }}</td><td class="num">{{ dg(b.value) }}</td><td class="num">{{ b.share_pct == null ? "—" : n2(b.share_pct) + "%" }}</td></tr></tbody></table></div>
		</section>
		<section v-if="cmp" class="card" style="flex:1 1 100%">
			<h2>{{ __("Kịch bản điều chỉnh") }}</h2>
			<template v-if="sc">
				<p><NcName :name="sc.title" :code="sc.name" /> <span class="tag t">{{ sc.status }}</span> · {{ __("{0} thay đổi", [sc.change_count]) }}</p>
				<ul v-if="sc.warnings.length" class="note w"><li v-for="(w, i) in sc.warnings" :key="i">{{ w }}</li></ul>
				<div class="tw"><table class="t"><thead><tr><th>{{ __("Dịch vụ") }}</th><th class="num">{{ __("Giá gốc") }}</th><th class="num">{{ __("Giá kịch bản") }}</th><th class="num">{{ __("Chênh") }}</th></tr></thead>
					<tbody><tr v-for="r in sc.rows" :key="r.technical_service + r.department"><td><NcName :name="r.service_name" :code="r.technical_service" /></td><td class="num">{{ dg(r.base_price) }}</td><td class="num">{{ dg(r.scenario_price) }}</td><td class="num">{{ r.diff == null ? "—" : dg(r.diff) + " · " + n2(r.diff_pct) + "%" }}</td></tr>
						<tr v-if="!sc.rows.length"><td colspan="4" class="mut">{{ __("Kịch bản chưa có thay đổi nào. Chấp nhận một gợi ý để tính lại giá.") }}</td></tr></tbody></table></div>
			</template>
			<p v-else class="mut">{{ __("Chưa có kịch bản. Chấp nhận một gợi ý sẽ tự tạo kịch bản; lần tính gốc không đổi.") }}</p>
			<button v-if="canScenario" type="button" class="b" :disabled="busy" @click="newScenario">{{ sc ? __("Bắt đầu kịch bản mới") : __("Tạo kịch bản") }}</button>
		</section>
		<NcConfirm v-if="dlg" :title="dlg.decision === 'Từ chối' ? __('Từ chối gợi ý') : __('Chấp nhận gợi ý')" :ok-label="dlg.decision === 'Từ chối' ? __('Từ chối') : __('Chấp nhận')" :identity="{ name: cur.service_name, code: dlg.g.name }" :consequence="dlg.decision === 'Từ chối' ? __('Gợi ý được đánh dấu từ chối, không đổi giá.') : dlg.g.requires_procedure_change ? __('Gửi yêu cầu sửa quy trình tới trưởng khoa. Giá chưa đổi.') : __('Thay đổi được ghi vào kịch bản và giá kịch bản tính lại. Lần tính gốc không đổi.')" :valid="dlg.decision !== 'Từ chối' || !!reason.trim()" :busy="busy" :error="dlgError" @close="dlg = null" @ok="decide">
			<label>{{ dlg.decision === "Từ chối" ? __("Lý do") + " *" : __("Ghi chú (tùy chọn)") }}<textarea v-model="reason" rows="3"></textarea></label>
		</NcConfirm>
		<NcConfirm v-if="req" :title="__('Đề xuất sửa quy trình')" :ok-label="__('Gửi đề xuất')" :identity="{ name: cur.service_name, code: cur.technical_service }" :consequence="__('Gửi yêu cầu tới trưởng khoa của khoa chủ trì. Giá chưa đổi.')" :valid="!!req.change.trim() && !!req.why.trim()" :busy="busy" :error="dlgError" @close="req = null" @ok="sendRequest">
			<label>{{ __("Đề xuất thay đổi") }} *<textarea v-model="req.change" rows="3"></textarea></label>
			<label>{{ __("Lý do") }} *<textarea v-model="req.why" rows="2"></textarea></label>
		</NcConfirm>
	</NcScreen>
</template>

<script>
import { computed, nextTick, ref, watch } from "vue";
import NcScreen from "../../components/NcScreen.vue";
import NcConfirm from "../../components/NcConfirm.vue";
import NcName from "../../components/NcName.vue";
import { call, getList } from "../../api.js";
import { withNames } from "../../names.js";
import { useLoad, toast } from "../../load.js";
import { dg, n0, n2, ngay } from "../../format.js";
import { __ } from "../../i18n.js";

const NONE = __("Chưa có giá tham chiếu cùng loại giá trong thời gian so sánh.");
// tc.gia.ss/<lần tính> (SCR-DSK-026; NORM-115 C11, T5): price_compare.get_comparison, get_service_detail, generate_suggestions,
// decide_suggestion; scenario.get_open_scenario, create_scenario, accept_suggestion. Client chỉ tính vị trí vẽ trên thanh, không tính giá.
export default {
	name: "PriceCompare",
	components: { NcScreen, NcConfirm, NcName },
	props: { arg: { type: String, default: "" }, readOnly: Boolean },
	setup(props) {
		const { state, data, error, reload } = useLoad(() => getList("NC Costing Run", { status: ["in", ["Đã tính", "Đã khóa"]], based_on_run: ["is", "not set"] }, ["name", "title", "status"], { order_by: "modified desc", limit_page_length: 0 }));
		const run = ref(props.arg);
		// Vào từ menu: mở luôn lần tính mới nhất.
		watch(data, (v) => v && v.length && !run.value && (run.value = v[0].name));
		const cmp = ref(null);
		const rows = ref([]);
		const sc = ref(null);
		const sel = ref("");
		const det = ref(null);
		const detail = ref(null);
		const note = ref("");
		const dNote = ref("");
		const dlg = ref(null);
		const dlgError = ref("");
		const req = ref(null);
		const reason = ref("");
		const busy = ref(false);
		const cur = computed(() => rows.value.find((r) => r.service_cost === sel.value) || null);
		const loadScenario = async () => (sc.value = await call("normcore.api.scenario.get_open_scenario", { run: run.value }).catch(() => null));
		watch(run, async (v) => {
			cmp.value = det.value = sc.value = null;
			rows.value = [];
			sel.value = note.value = "";
			if (!v) return;
			try {
				const r = await call("normcore.api.price_compare.get_comparison", { run: v });
				const named = await withNames(r.rows, ["department"]);
				if (run.value !== v) return;
				cmp.value = r;
				rows.value = named;
				await loadScenario();
			} catch (e) {
				note.value = e.message;
			}
		}, { immediate: true });
		const loadDetail = async () => (det.value = await call("normcore.api.price_compare.get_service_detail", { service_cost: sel.value }));
		async function work(fn, done, errRef) {
			busy.value = true;
			(errRef || dNote).value = "";
			try {
				const r = await fn();
				if (done) toast(typeof done === "function" ? done(r) : done);
				return true;
			} catch (e) {
				(errRef || dNote).value = (e.messages && e.messages.join("\n")) || e.message;
				return false;
			} finally {
				busy.value = false;
			}
		}
		return {
			state, error, reload, run, cmp, rows, sc, sel, det, detail, note, dNote, dlg, dlgError, reason, busy, cur, NONE, dg, n0, n2, ngay, __,
			runs: computed(() => data.value || []),
			canScenario: computed(() => !props.readOnly && ((window.nc_boot.boot || {}).personas || []).some((p) => p.key === "tc")),
			at: (v, r) => Math.min(100, Math.max(0, ((v - r.min) / (r.max - r.min)) * 100)),
			comment: (r) => {
				if (!r.count) return NONE;
				if (r.deviation_pct == null) return r.label;
				const p = Number(r.deviation_pct);
				return p === 0 ? __("Bằng trung vị") : p > 0 ? __("Cao hơn trung vị {0}%", [n2(p)]) : __("Thấp hơn trung vị {0}%", [n2(-p)]);
			},
			open: async (r) => {
				sel.value = r.service_cost;
				det.value = null;
				await work(loadDetail);
				await nextTick();
				if (detail.value) detail.value.focus();
			},
			generate: () => work(async () => {
				const r = await call("normcore.api.price_compare.generate_suggestions", { service_cost: sel.value });
				await loadDetail();
				return r;
			}, (r) => (r.length ? __("Có {0} gợi ý cho {1}", [r.length, cur.value.service_name]) : __("Không có gợi ý nào: chưa đủ dữ liệu so sánh hoặc giá trong ngưỡng"))),
			ask: (g, decision) => ((reason.value = dlgError.value = ""), (dlg.value = { g, decision })),
			decide: async () => {
				const { g, decision } = dlg.value;
				const ok = await work(() => (decision === "Chấp nhận" ? call("normcore.api.scenario.accept_suggestion", { name: g.name, note: reason.value.trim() || null }) : call("normcore.api.price_compare.decide_suggestion", { name: g.name, decision, reason: reason.value.trim() })), __("Đã {0} gợi ý {1}", [decision.toLowerCase(), g.name]), dlgError);
				if (!ok) return;
				dlg.value = null;
				await work(loadDetail);
				await loadScenario();
			},
			req,
			sendRequest: async () => {
				const x = req.value;
				if (await work(() => call("normcore.api.scenario.request_procedure_change", { service_cost: sel.value, proposed_change: x.change.trim(), reason: x.why.trim() }), (r) => __("Đã gửi yêu cầu {0}", [r.change_request]) + (r.warnings.length ? ". " + r.warnings.join(" ") : ""), dlgError)) req.value = null;
			},
			newScenario: () => work(async () => {
				const r = await call("normcore.api.scenario.create_scenario", { run: run.value });
				await loadScenario();
				return r;
			}, (r) => __("Đã tạo kịch bản {0}", [r.name]), note),
		};
	},
};
</script>
