<template>
	<section ref="box" class="card" style="flex:2 1 560px" tabindex="-1">
		<h2><NcName :name="cur.service_name" :code="cur.technical_service" /></h2>
		<p v-if="note" class="note e pre" role="alert">{{ note }}</p>
		<p v-if="!det && !note" class="mut" role="status">{{ __("Đang tải…") }}</p>
		<template v-if="det">
			<p>{{ comment }} <span v-if="det.stats.sufficient" class="tag" :class="det.stats.exceeds ? 'w' : 'p'">{{ det.stats.exceeds ? __("Vượt ngưỡng {0}%", [n2(det.stats.tolerance)]) : __("Trong ngưỡng {0}%", [n2(det.stats.tolerance)]) }}</span></p>
			<p class="mut">{{ det.stats.adjustment_label }}</p>
			<h3>{{ __("Gợi ý điều chỉnh") }}</h3>
			<div v-if="result" class="note" role="status">
				<p>{{ result.text }}</p>
				<ul v-if="result.warnings.length"><li v-for="(w, i) in result.warnings" :key="i">{{ w }}</li></ul>
				<p class="acts"><a v-for="l in result.links" :key="l[1]" :href="l[1]">{{ l[0] }}</a></p>
			</div>
			<p v-if="!det.suggestions.length" class="mut">{{ !det.stats.sufficient ? __("Chưa đủ giá tham chiếu để sinh gợi ý.") : !det.stats.exceeds ? __("Giá trong ngưỡng, không cần điều chỉnh.") : det.can_generate && !readOnly ? __("Chưa có gợi ý. Bấm Sinh gợi ý để hệ thống rà theo quy tắc.") : __("Chưa có gợi ý.") }}</p>
			<div v-for="g in det.suggestions" :key="g.name" class="sp" style="padding:10px 14px;margin:8px 0">
				<p><span class="tag" :class="g.status === 'Mới' ? 't' : g.status === 'Từ chối' ? '' : 'p'">{{ g.status }}</span> <span v-if="g.requires_procedure_change" class="tag w">{{ __("Cần sửa quy trình") }}</span></p>
				<p>{{ g.text }}</p>
				<p class="mut">{{ __("Tác động ước tính") }}: {{ g.estimated_impact == null ? __("chưa tính được") : dg(g.estimated_impact) }}<template v-if="g.decided_by"> · {{ __("{0} quyết định {1}", [who[g.decided_by] || g.decided_by, ngayGio(g.decided_on)]) }}</template><template v-if="g.decision_reason"> · {{ __("Lý do") }}: {{ g.decision_reason }}</template><template v-if="g.change_request"> · <a :href="recordOf('NC Procedure Change Request', g.change_request)">{{ __("Yêu cầu sửa quy trình {0}", [g.change_request]) }}</a></template></p>
				<div v-if="g.status === 'Mới' && det.can_decide && !readOnly" class="acts"><button type="button" class="b s p" :disabled="busy" @click="ask(g, 'Chấp nhận')">{{ g.requires_procedure_change ? __("Chuyển yêu cầu sửa quy trình") : __("Chấp nhận") }}</button><button type="button" class="b s" :disabled="busy" @click="ask(g, 'Từ chối')">{{ __("Từ chối") }}</button></div>
			</div>
			<p v-if="det.suggestions.length" class="mut">{{ __("Tác động là số ước tính, chưa tính lại phân bổ cấp 2.") }}</p>
			<div class="bs">
				<button v-if="det.can_generate && !readOnly" type="button" class="b" :disabled="busy" @click="generate">{{ __("Sinh gợi ý") }}</button>
				<button v-if="det.can_request_change && !readOnly" type="button" class="b" :disabled="busy" @click="((req = { change: '', why: '' }), (dlgError = ''))">{{ __("Đề xuất sửa quy trình") }}</button>
				<a class="b" :href="recordOf('NC Service Cost', cur.service_cost)">{{ __("Bảng giải trình") }}</a>
			</div>
		</template>
		<NcConfirm v-if="dlg" :title="dlg.decision === 'Từ chối' ? __('Từ chối gợi ý') : __('Chấp nhận gợi ý')" :ok-label="dlg.decision === 'Từ chối' ? __('Từ chối') : __('Chấp nhận')" :identity="{ name: cur.service_name, code: dlg.g.name }" :consequence="dlg.decision === 'Từ chối' ? __('Gợi ý được đánh dấu từ chối, không đổi giá.') : dlg.g.requires_procedure_change ? __('Gửi yêu cầu sửa quy trình tới trưởng khoa. Giá chưa đổi.') : __('Thay đổi được ghi vào kịch bản và giá kịch bản tính lại. Lần tính gốc không đổi.')" :valid="dlg.decision !== 'Từ chối' || !!reason.trim()" :busy="busy" :error="dlgError" @close="dlg = null" @ok="decide">
			<label>{{ dlg.decision === "Từ chối" ? __("Lý do") + " *" : __("Ghi chú (tùy chọn)") }}<textarea v-model="reason" rows="3"></textarea></label>
		</NcConfirm>
		<NcConfirm v-if="req" :title="__('Đề xuất sửa quy trình')" :ok-label="__('Gửi đề xuất')" :identity="{ name: cur.service_name, code: cur.technical_service }" :consequence="__('Gửi yêu cầu tới trưởng khoa của khoa chủ trì. Giá chưa đổi.')" :valid="!!req.change.trim() && !!req.why.trim()" :busy="busy" :error="dlgError" @close="req = null" @ok="sendRequest">
			<label>{{ __("Đề xuất thay đổi") }} *<textarea v-model="req.change" rows="3"></textarea></label>
			<label>{{ __("Lý do") }} *<textarea v-model="req.why" rows="2"></textarea></label>
		</NcConfirm>
	</section>
	<section v-if="det" class="card" style="flex:1 1 420px">
		<h3>{{ __("Giá tham chiếu đã dùng") }}</h3>
		<div class="tw"><table class="t"><thead><tr><th>{{ __("Cơ sở") }}</th><th class="num">{{ __("Giá") }}</th><th v-if="args.use_adjusted" class="num">{{ __("Giá quy đổi") }}</th><th>{{ __("Ngày") }}</th><th>{{ __("Nguồn") }}</th></tr></thead>
			<tbody><tr v-for="p in det.prices" :key="p.name"><td>{{ p.facility_name || p.facility }}<small class="mut"> {{ [p.province, p.facility_level, p.ownership].filter(Boolean).join(" · ") }}</small></td><td class="num">{{ dg(p.price) }}</td>
				<td v-if="args.use_adjusted" class="num"><template v-if="p.adjusted && p.adjusted.adjusted_price != null">{{ dg(p.adjusted.adjusted_price) }}<small class="mut"> {{ n2(p.adjusted.index_effective) }} → {{ n2(p.adjusted.index_target) }}</small></template><span v-else class="tag w">{{ __("Thiếu chỉ số giá") }}</span></td>
				<td>{{ ngay(p.effective_date) }}</td><td><a v-if="web(p.source_url)" :href="p.source_url" target="_blank" rel="noopener noreferrer">{{ p.source_doc_no || __("Mở nguồn") }}</a><template v-else>{{ p.source_doc_no || "—" }}</template></td></tr>
				<tr v-if="!det.prices.length"><td :colspan="args.use_adjusted ? 5 : 4" class="mut">{{ __("Chưa có giá tham chiếu cùng loại giá trong thời gian so sánh.") }} <a v-if="finance" href="#tc.gia.tc">{{ __("Nhập giá tham chiếu") }}</a></td></tr></tbody></table></div>
		<details v-if="det.excluded.length"><summary>{{ __("Giá không dùng ({0})", [det.excluded.length]) }}</summary>
			<ul><li v-for="p in det.excluded" :key="p.name">{{ p.facility_name || p.facility }} · {{ dg(p.price) }} · {{ ngay(p.effective_date) }}: {{ p.reason }}</li></ul></details>
		<h3>{{ __("Cơ cấu giá thành") }}</h3>
		<div class="tw"><table class="t"><thead><tr><th>{{ __("Nhóm") }}</th><th>{{ __("Cấu phần") }}</th><th class="num">{{ __("Số tiền") }}</th><th style="min-width:120px">{{ __("Tỷ trọng") }}</th></tr></thead>
			<tbody><tr v-for="b in det.breakdown.rows" :key="b.field"><td class="mut">{{ b.group }}</td><td>{{ b.label }}</td><td class="num">{{ dg(b.value) }}</td><td>{{ b.share_pct == null ? "—" : n2(b.share_pct) + "%" }}<i v-if="b.share_pct > 0" aria-hidden="true" :style="{ display: 'block', height: '6px', borderRadius: '3px', background: 'var(--pri)', width: Math.min(100, b.share_pct) + '%' }"></i></td></tr>
				<tr><td colspan="2"><b>{{ __("Giá thành đầy đủ") }}</b></td><td class="num"><b>{{ dg(det.breakdown.full_cost) }}</b></td><td></td></tr></tbody></table></div>
	</section>
</template>

<script>
import { computed, nextTick, onMounted, ref, watch } from "vue";
import NcConfirm from "../../components/NcConfirm.vue";
import NcName from "../../components/NcName.vue";
import { call } from "../../api.js";
import { useWork, toast } from "../../load.js";
import { nameMap } from "../../names.js";
import { recordOf } from "../../routes.js";
import { dg, n2, ngay, ngayGio } from "../../format.js";
import { __ } from "../../i18n.js";

const PC = "normcore.api.price_compare.";
const SC = "normcore.api.scenario.";
// Chi tiết một dịch vụ ở Bàn so sánh giá: giá tham chiếu, cơ cấu, gợi ý và quyết định. Nút ghi theo cờ quyền của API.
export default {
	name: "PriceDetail",
	components: { NcConfirm, NcName },
	props: { cur: { type: Object, required: true }, args: { type: Object, required: true }, stamp: { type: Number, default: 0 }, run: { type: String, required: true }, finance: Boolean, readOnly: Boolean },
	emits: ["changed"],
	setup(props, { emit }) {
		const box = ref(null);
		const det = ref(null);
		const who = ref({});
		const dlg = ref(null);
		const dlgError = ref("");
		const req = ref(null);
		const reason = ref("");
		const result = ref(null);
		const { busy, note, work } = useWork();
		const load = async () => {
			const r = await call(PC + "get_service_detail", { service_cost: props.cur.service_cost, ...props.args });
			who.value = await nameMap("User", "full_name", r.suggestions.map((g) => g.decided_by));
			det.value = r;
		};
		onMounted(async () => {
			await work(load);
			await nextTick();
			if (box.value) box.value.focus();
		});
		watch(() => props.stamp, () => work(load)); // đổi bộ lọc hoặc vừa quyết định
		// Ghi trong hộp thoại: lỗi hiện trong hộp, hộp còn mở.
		async function send(fn) {
			busy.value = true;
			dlgError.value = "";
			try {
				return await fn();
			} catch (e) {
				dlgError.value = (e.messages && e.messages.join("\n")) || e.message;
				return null;
			} finally {
				busy.value = false;
			}
		}
		const outcome = (r) => {
			const links = [];
			if (r.scenario) links.push([__("Xem kịch bản {0}", [r.scenario]), recordOf("NC Costing Run", r.scenario)]);
			if (r.norm_set) links.push([__("Mở bộ định mức {0}", [r.norm_set]), recordOf("NC Norm Set", r.norm_set)]);
			if (r.change_request) links.push([__("Mở yêu cầu {0}", [r.change_request]), recordOf("NC Procedure Change Request", r.change_request)]);
			const text =
				r.outcome === "scenario"
					? __("Đã ghi vào kịch bản. Giá kịch bản của dịch vụ này: {0}.", [dg(r.scenario_price)]) + (r.norm_set ? " " + (r.norm_set_created ? __("Đã tạo phiên bản nháp của bộ định mức để khoa rà.") : __("Đã cập nhật bản nháp bộ định mức đang có.")) : "")
					: r.outcome === "procedure_request"
						? __("Đã chuyển yêu cầu sửa quy trình tới khoa.")
						: __("Đã ghi quyết định. Giá không đổi.");
			return { text, links, warnings: r.warnings || [] };
		};
		return {
			box, det, who, dlg, dlgError, req, reason, result, busy, note, recordOf, dg, n2, ngay, ngayGio, __,
			web: (u) => /^https?:\/\//i.test(u || ""),
			comment: computed(() => {
				const s = det.value.stats;
				if (!s.count) return __("Chưa có giá tham chiếu cùng loại giá trong thời gian so sánh.");
				if (!s.sufficient || s.deviation_pct == null) return s.label || __("Chưa đủ dữ liệu so sánh");
				const p = Number(s.deviation_pct);
				return p === 0 ? __("Bằng trung vị") : p > 0 ? __("Cao hơn trung vị {0}%", [n2(p)]) : __("Thấp hơn trung vị {0}%", [n2(-p)]);
			}),
			generate: () =>
				work(async () => {
					const r = await call(PC + "generate_suggestions", { service_cost: props.cur.service_cost, ...props.args });
					emit("changed");
					return r;
				}, (r) => (r.length ? __("Có {0} gợi ý cho {1}", [r.length, props.cur.service_name]) : __("Không có gợi ý nào: chưa đủ dữ liệu so sánh hoặc giá trong ngưỡng"))),
			ask: (g, decision) => ((reason.value = dlgError.value = ""), (dlg.value = { g, decision })),
			decide: async () => {
				const { g, decision } = dlg.value;
				const yes = decision === "Chấp nhận";
				const r = await send(() => (yes ? call(SC + "accept_suggestion", { name: g.name, note: reason.value.trim() || null }) : call(PC + "decide_suggestion", { name: g.name, decision, reason: reason.value.trim() }).then((x) => x || {})));
				if (!r) return;
				dlg.value = null;
				result.value = yes ? outcome(r) : null;
				toast(__("Đã {0} gợi ý {1}", [decision.toLowerCase(), g.name]));
				emit("changed");
			},
			sendRequest: async () => {
				const x = req.value;
				const r = await send(() => call(SC + "request_procedure_change", { service_cost: props.cur.service_cost, proposed_change: x.change.trim(), reason: x.why.trim() }));
				if (!r) return;
				req.value = null;
				result.value = outcome({ ...r, outcome: "procedure_request" });
				toast(__("Đã gửi yêu cầu {0}", [r.change_request]));
			},
		};
	},
};
</script>
