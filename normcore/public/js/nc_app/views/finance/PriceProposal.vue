<template>
	<NcScreen :title="d ? __('Phương án giá · {0}', [d.doc.title]) : __('Phương án giá')" :sub="d ? [d.doc.name, d.doc.costing_run].join(' · ') : __('Chọn một phương án giá.')" :state="state" :error="error" :read-only="readOnly" @retry="reload">
		<section v-if="!d" class="card" style="flex:2 1 560px">
			<div class="tbar">
				<label>{{ __("Tìm") }}<input v-model="q" type="search" :placeholder="__('Tên hoặc mã')" /></label>
				<label>{{ __("Trạng thái") }}<select v-model="fState"><option value="">{{ __("Tất cả") }}</option><option v-for="s in STATES" :key="s" :value="s">{{ s }}</option></select></label>
				<label>{{ __("Loại giá") }}<select v-model="fCat"><option value="">{{ __("Tất cả") }}</option><option v-for="c in cats" :key="c[0]" :value="c[0]">{{ c[1] }}</option></select></label>
			</div>
			<div class="tw">
				<table class="t">
					<thead><tr><th>{{ __("Phương án") }}</th><th>{{ __("Lần tính") }}</th><th>{{ __("Loại giá") }}</th><th>{{ __("Áp dụng từ") }}</th><th>{{ __("Trạng thái") }}</th><th></th></tr></thead>
					<tbody>
						<tr v-for="r in list.slice(start, start + 50)" :key="r.name"><td><NcName :name="r.title" :code="r.name" /></td><td><NcName :name="r.costing_run_label" :code="r.costing_run" /></td><td>{{ r.price_category_label || r.price_category }}</td><td>{{ ngay(r.apply_from) }}</td><td><span class="tag" :class="tone(r.workflow_state)">{{ r.workflow_state }}</span></td>
							<td><a class="b s" :href="'#' + screen + '/' + encodeURIComponent(r.name)">{{ __("Mở") }}</a></td></tr>
						<tr v-if="!list.length"><td colspan="6" class="mut">{{ fState ? __("Không có phương án nào ở trạng thái {0}.", [fState]) : __("Chưa có phương án giá nào.") }}</td></tr>
					</tbody>
				</table>
			</div>
			<NcPager :start="start" :total="list.length" @go="start = $event" />
		</section>
		<section v-if="!d && screen === 'tc.gia.pa' && !readOnly" class="card" style="flex:1 1 300px">
			<h2>{{ __("Tạo phương án giá") }}</h2>
			<NcPicker v-model="nw.run" :fetcher="sources" :title="nw.runTitle" :label="__('Lần tính đã khóa hoặc kịch bản của nó')" required @picked="nw.runTitle = $event.title" />
			<label>{{ __("Tên phương án") }}<input v-model="nw.title" type="text" /></label>
			<label>{{ __("Áp dụng từ") }}<input v-model="nw.from" type="date" /></label>
			<p v-if="note" class="note e" role="alert">{{ note }}</p>
			<button type="button" class="b p" :disabled="busy || !nw.run" @click="create">{{ __("Tạo phương án giá") }}</button>
		</section>
		<section v-else-if="d" class="card" style="flex:1 1 100%">
			<p><span class="tag" :class="tone(d.doc.workflow_state)">{{ d.doc.workflow_state }}</span> · {{ __("Áp dụng từ") }} {{ ngay(d.doc.apply_from) }} · {{ __("{0} dịch vụ", [d.summary.count]) }}<span v-if="d.summary.adjusted"> · {{ __("{0} dòng đổi khác giá làm tròn", [d.summary.adjusted]) }}</span><span v-if="d.summary.below_cost"> · <b>{{ below }}</b><template v-if="d.summary.unacked"> ({{ __("{0} dòng Giám đốc chưa xác nhận đã xem", [d.summary.unacked]) }})</template></span></p>
			<div v-if="rejected" class="note w"><strong>{{ __("Phương án bị trả lại") }}</strong><p class="pre">{{ rejected.text }}</p><p class="mut">{{ rejected.by }} · {{ ngayGio(rejected.on) }}</p></div>
			<dl class="kv">
				<div><dt>{{ __("Nguồn") }}</dt><dd><a :href="recordOf('NC Costing Run', d.source.run)">{{ d.source.run }}</a><template v-if="d.source.based_on_run"> · {{ __("Kịch bản của {0}", [d.source.based_on_run]) }}</template><template v-if="screen === 'tc.gia.pa'"> · <a :href="'#tc.gia.ss/' + encodeURIComponent(d.source.based_on_run || d.source.run)">{{ __("Bàn so sánh giá") }}</a></template></dd></div>
				<div><dt>{{ __("Loại giá") }}</dt><dd>{{ catName || d.doc.price_category }}</dd></div>
				<div><dt>{{ __("Cấp quyết định giá") }}</dt><dd>{{ d.approval_authority || "—" }}</dd></div>
				<div v-if="d.doc.authority_doc_no"><dt>{{ __("Văn bản phê duyệt") }}</dt><dd>{{ d.doc.authority_doc_no }} · {{ ngay(d.doc.authority_doc_date) }}</dd></div>
			</dl>
			<p v-if="d.confirmations.length" class="mut">{{ __("Khoa xác nhận") }}: <template v-for="(c, i) in d.confirmations" :key="c.name">{{ i ? "; " : "" }}{{ c.department_name || c.department }} ({{ c.confirmed_by ? __("đã xác nhận, {0}, {1}", [c.user_name || c.confirmed_by, ngayGio(c.confirmed_on)]) + (c.note ? ": " + c.note : "") : __("chưa xác nhận") }})</template></p>
			<p v-if="d.revenue">{{ __("Tác động doanh thu ước tính") }}: <b>{{ signed(d.revenue.total) }}</b>{{ " " }}<small class="mut">{{ __("(giá đề xuất − giá hiện hành) × sản lượng năm {0}, kịch bản {1}; đủ số liệu {2} trên {3} dòng.", [d.revenue.fiscal_year, d.revenue.scenario, d.revenue.known, d.revenue.count]) }}</small></p>
			<div v-if="editable" class="form-grid"><label>{{ __("Tên phương án") }} *<input type="text" :value="d.doc.title" @change="setTitle($event.target)" /></label><label>{{ __("Ngày áp dụng") }} *<input type="date" :value="d.doc.apply_from || ''" @change="setFrom($event.target.value)" /></label></div>
			<p v-if="note" class="note e pre" role="alert">{{ note }}</p>
			<div class="tw">
				<table class="t">
					<thead><tr><th>{{ __("Dịch vụ") }}</th><th class="num">{{ __("Giá hiện hành") }}</th><th class="num">{{ __("Giá thành") }}</th><th class="num">{{ __("Giá tính") }}</th><th class="num">{{ __("Giá làm tròn") }}</th><th class="num">{{ __("Trung vị tham chiếu") }}</th><th class="num">{{ __("Giá đề xuất") }}</th><th v-if="ruled" class="num">{{ __("Giá được duyệt") }}</th><th class="num">{{ __("So với hiện hành") }}</th><th v-if="d.revenue" class="num">{{ __("Tác động doanh thu mỗi năm") }}</th><th class="num">{{ __("Chênh với giá thành") }}</th><th>{{ __("Ghi chú") }}</th></tr></thead>
					<tbody>
						<template v-for="i in d.items" :key="i.name">
							<tr :class="{ wa: i.below_cost }">
								<td><NcName :name="i.service_name" :code="i.technical_service" /><small v-if="i.department" class="mut">{{ deptName(i.department) }}</small></td>
								<td class="num"><template v-if="i.current_price != null">{{ dg(i.current_price) }}<small class="mut"> {{ __("từ {0}", [ngay(i.current_price_from)]) }}</small></template><span v-else class="mut">{{ __("Chưa có") }}</span></td>
								<td class="num">{{ dg(i.full_cost) }}</td><td class="num">{{ dg(i.calculated_price) }}</td><td class="num">{{ dg(i.rounded_price) }}</td><td class="num"><template v-if="i.benchmark_median">{{ dg(i.benchmark_median) }}<small class="mut"> {{ __("{0} cơ sở", [n0(i.benchmark_count)]) }}</small></template><span v-else class="mut">{{ __("Chưa có") }}</span></td><td class="num"><b>{{ dg(i.proposed_price) }}</b></td><td v-if="ruled" class="num"><b>{{ dg(i.authority_price) }}</b></td>
								<td class="num">{{ diff(i.diff_vs_current, i.diff_vs_current_pct) }}</td><td v-if="d.revenue" class="num">{{ signed(i.revenue_impact) }}<small v-if="i.volume != null" class="mut"> {{ __("{0} lượt", [n0(i.volume)]) }}</small></td><td class="num">{{ diff(i.diff_vs_cost, i.diff_vs_cost_pct) }}</td>
								<td>
									<span v-if="i.below_cost && i.below_cost_reason === 'rounding'" class="tag w">{{ __("Dưới giá thành do làm tròn (−{0})", [dg(i.below_cost_gap)]) }}</span>
									<span v-else-if="i.below_cost" class="tag e">{{ __("Dưới giá thành") }}</span>
									<span v-if="i.director_ack" class="tag p">{{ __("Giám đốc đã xem") }}</span>
									<label v-if="i.below_cost && canApprove"><input v-model="ack" type="checkbox" :value="i.name" /> {{ __("Tôi đã xem dòng này") }}</label>
									<button v-if="i.needs_basis || i.adjustment_basis || editable" type="button" class="tag" :class="i.needs_basis && !i.adjustment_basis ? 'w' : ''" @click="openBasis(i)">{{ i.adjustment_basis ? __("Xem căn cứ") : i.needs_basis ? __("Cần căn cứ") : __("Sửa giá") }}</button>
								</td>
							</tr>
							<tr v-if="basis && basis.name === i.name"><td :colspan="10 + (d.revenue ? 1 : 0) + (ruled ? 1 : 0)">
								<form v-if="editable" class="form-grid" @submit.prevent="saveBasis">
									<label>{{ __("Giá đề xuất (đ)") }} *<input v-model="basis.price" type="text" inputmode="numeric" /></label>
									<label class="full">{{ __("Căn cứ điều chỉnh") }}<textarea v-model="basis.text" rows="3"></textarea></label>
									<div class="bs"><button type="button" class="b" @click="basis = null">{{ __("Hủy") }}</button><button type="submit" class="b p" :disabled="busy || !(num(basis.price) > 0)">{{ __("Lưu dòng") }}</button></div>
								</form>
								<p v-else class="note pre">{{ i.adjustment_basis || __("Dòng này chưa ghi căn cứ điều chỉnh.") }}</p>
							</td></tr>
						</template>
					</tbody>
				</table>
			</div>
			<details v-if="d.history.length"><summary>{{ __("Các bước đã qua ({0})", [d.history.length]) }}</summary><ul><li v-for="(h, i) in d.history" :key="i"><span class="mut">{{ ngayGio(h.on) }} · {{ h.by }}</span> · <span class="pre">{{ h.text }}</span></li></ul></details>
		</section>
		<NcActivity v-if="d" doctype="NC Price Proposal" :name="d.doc.name" />
		<template v-if="d" #act>
			<p>{{ hint }}</p>
			<div class="bs">
				<a class="b" :href="'#' + screen">{{ __("Đổi phương án") }}</a>
				<button type="button" class="b" :disabled="busy" @click="exportXlsx">{{ __("Tải bảng so sánh giá") }}</button>
				<button v-if="actions.includes(RECORD)" type="button" class="b p" :disabled="busy" @click="openRecord">{{ __(RECORD) }}</button>
				<button v-for="a in actions.filter((x) => x !== RECORD)" :key="a" type="button" class="b" :class="{ p: a !== 'Từ chối' }" :disabled="busy || (a === 'Phê duyệt' && d.summary.below_cost > ack.length)" @click="ask(a)">{{ __(a) }}</button>
			</div>
		</template>
		<NcConfirm v-if="dlg" :title="__('{0} phương án giá', [dlg])" :ok-label="__(dlg)" :identity="{ name: d.doc.title, code: d.doc.name }" :consequence="__(TEXT[dlg] || '')" :warnings="dlgWarnings" :valid="dlg === 'Từ chối' ? !!reason.trim() : dlg !== 'Xác nhận' || picks.length > 0" :busy="busy" :error="dlgError" @close="dlg = ''" @ok="act">
			<label v-if="dlg === 'Từ chối'">{{ __("Lý do") }} *<textarea v-model="reason" rows="3"></textarea></label>
			<template v-if="dlg === 'Xác nhận'">
				<fieldset v-if="d.my_departments.length > 1"><legend>{{ __("Khoa xác nhận") }}</legend><label v-for="x in d.my_departments" :key="x"><input v-model="picks" type="checkbox" :value="x" /> {{ deptName(x) }}</label></fieldset>
				<label>{{ __("Ghi chú (tùy chọn)") }}<textarea v-model="reason" rows="2"></textarea></label>
			</template>
		</NcConfirm>
		<NcConfirm v-if="rec" :title="__(RECORD)" :ok-label="__('Ghi kết quả')" :identity="{ name: d.doc.title, code: d.doc.name }" :consequence="__('Giá được cấp thẩm quyền duyệt nằm cạnh giá đã trình và ghi vào lịch sử giá của từng dịch vụ. Không sửa lại được.')" :valid="recValid" :busy="busy" :error="dlgError" @close="rec = null" @ok="record">
			<label>{{ __("Số văn bản phê duyệt") }} *<input v-model="rec.no" type="text" /></label>
			<label>{{ __("Ngày văn bản") }} *<input v-model="rec.date" type="date" /></label>
			<label>{{ __("Áp dụng từ") }}<input v-model="rec.from" type="date" /></label>
			<label v-for="i in d.items" :key="i.name">{{ i.service_name }} · {{ __("đã trình {0}", [dg(i.proposed_price)]) }} *<input v-model="rec.prices[i.name]" type="text" inputmode="numeric" /></label>
		</NcConfirm>
	</NcScreen>
</template>

<script>
import { computed, reactive, ref, watch } from "vue";
import NcScreen from "../../components/NcScreen.vue";
import NcConfirm from "../../components/NcConfirm.vue";
import NcName from "../../components/NcName.vue";
import NcPager from "../../components/NcPager.vue";
import NcPicker from "../../components/NcPicker.vue";
import NcActivity from "../../components/NcActivity.vue";
import { call, getDoc, getList, save, setValue } from "../../api.js";
import { useLoad, toast, toastNext } from "../../load.js";
import { nameMap, withNames } from "../../names.js";
import { download } from "../../upload.js";
import { readNumber } from "../../fields.js";
import { recordOf } from "../../routes.js";
import { dg, n0, n2, ngay, ngayGio, num } from "../../format.js";
import { __ } from "../../i18n.js";

const STATES = ["Nháp", "Chờ khoa xác nhận", "Chờ phê duyệt", "Đã duyệt", "Đã duyệt nội bộ, chờ trình", "Đã được cấp thẩm quyền duyệt"];
const RECORD = "Ghi kết quả phê duyệt";
const DEFAULT_STATE = { "gd.pa": "Chờ phê duyệt", "tk.pa": "Chờ khoa xác nhận" };
const TEXT = {
	"Gửi duyệt": "Phương án chuyển tới các khoa có dịch vụ trong phương án để xác nhận. Sau khi gửi không sửa được giá.",
	"Xác nhận": "Khoa đồng ý với giá đề xuất của các dịch vụ thuộc khoa. Đủ các khoa thì phương án chuyển tới Giám đốc.",
	"Phê duyệt": "Giá đề xuất trở thành giá được duyệt từ ngày áp dụng và ghi vào lịch sử giá của từng dịch vụ.",
	"Từ chối": "Phương án trở về Nháp để Tài chính sửa và gửi lại.",
};
// tc.gia.pa, tk.pa, gd.pa (SCR-DSK-027; NORM-115 UI 3.9, T10): price_proposal.get_proposal, apply_action, create_proposal.
// Mọi số tiền và phần trăm do API trả; dòng dưới giá thành phải tích riêng trước khi Phê duyệt.
export default {
	name: "PriceProposal",
	components: { NcScreen, NcConfirm, NcName, NcPager, NcPicker, NcActivity },
	props: { arg: { type: String, default: "" }, screen: { type: String, default: "tc.gia.pa" }, readOnly: Boolean },
	setup(props) {
		const { state, data, error, reload, refresh } = useLoad(async () => {
			if (props.arg && !props.arg.startsWith("+")) return call("normcore.api.price_proposal.get_proposal", { proposal: props.arg });
			return withNames(await getList("NC Price Proposal", null, ["name", "title", "costing_run", "price_category", "apply_from", "workflow_state"], { order_by: "modified desc", limit_page_length: 0 }), ["costing_run", "price_category"]);
		});
		const q = ref("");
		const fState = ref(DEFAULT_STATE[props.screen] || "");
		const fCat = ref("");
		const catName = ref("");
		const start = ref(0);
		watch([q, fState, fCat], () => (start.value = 0));
		const ack = ref([]);
		const busy = ref(false);
		const note = ref("");
		const dlg = ref("");
		const dlgError = ref("");
		const reason = ref("");
		const picks = ref([]); // khoa mà người dùng xác nhận trong hộp thoại
		const basis = ref(null);
		// #tc.gia.pa/+<lần tính>: danh sách với ô tạo đã điền sẵn lần tính (mở từ màn Các lần tính giá).
		const isNew = props.arg.startsWith("+");
		const nw = reactive({ run: isNew ? props.arg.slice(1) : "", runTitle: "", title: "", from: "" });
		const rec = ref(null);
		const d = computed(() => (props.arg && !isNew ? data.value : null));
		// Tách dòng thấp hơn giá thành thật và dòng chỉ thấp do làm tròn (L4); cờ và việc Giám đốc xác nhận không đổi.
		const below = computed(() => {
			const low = d.value ? d.value.items.filter((i) => i.below_cost) : [];
			const small = low.filter((i) => i.below_cost_reason === "rounding").length;
			return [low.length > small && __("{0} dòng dưới giá thành", [low.length - small]), small && __("{0} dòng thấp hơn giá thành do làm tròn", [small])].filter(Boolean).join(", ");
		});
		watch(d, async (v) => v && (catName.value = (await nameMap("NC Price Category", "category_name", [v.doc.price_category]))[v.doc.price_category] || ""), { immediate: true });
		if (nw.run) nameMap("NC Costing Run", "title", [nw.run]).then((m) => (nw.runTitle = m[nw.run] || ""));
		// Nguồn hợp lệ (FR-PRICE-001): lần tính đã khóa, hoặc kịch bản đã tính của lần tính đã khóa. Máy chủ kiểm lại khi tạo.
		let pool = null;
		async function sources(txt) {
			pool = pool || (await getList("NC Costing Run", { status: ["in", ["Đã tính", "Đã khóa"]] }, ["name", "title", "status", "based_on_run"], { order_by: "modified desc", limit_page_length: 0 }));
			const locked = new Set(pool.filter((r) => r.status === "Đã khóa").map((r) => r.name));
			const t = String(txt || "").trim().toLowerCase();
			return pool
				.filter((r) => (r.based_on_run ? r.status === "Đã tính" && locked.has(r.based_on_run) : r.status === "Đã khóa"))
				.filter((r) => !t || [r.name, r.title].join(" ").toLowerCase().includes(t))
				.map((r) => ({ name: r.name, title: (r.title || r.name) + (r.based_on_run ? " · " + __("Kịch bản của {0}", [r.based_on_run]) : "") }));
		}
		const editable = computed(() => !!d.value && !props.readOnly && d.value.doc.workflow_state === "Nháp" && d.value.actions.includes("Gửi duyệt"));
		const deptName = (code) => ((d.value.confirmations.find((c) => c.department === code) || {}).department_name || code);
		async function run(fn, done, errRef) {
			busy.value = true;
			(errRef || note).value = "";
			try {
				await fn();
				if (done) toast(done);
				if (props.arg) await refresh();
				return true;
			} catch (e) {
				(errRef || note).value = (e.messages && e.messages.join("\n")) || e.message;
				return false;
			} finally {
				busy.value = false;
			}
		}
		const what = () => d.value.doc.title + " · " + d.value.doc.name;
		return {
			state, error, reload, d, q, fState, start, ack, busy, note, dlg, dlgError, reason, picks, sources, fCat, catName, recordOf, ngayGio, basis, nw, editable, deptName, STATES, TEXT, RECORD, dg, n0, n2, ngay, num, __,
			cats: computed(() => (d.value || !data.value ? [] : [...new Map(data.value.filter((r) => r.price_category).map((r) => [r.price_category, r.price_category_label || r.price_category]))])),
			rejected: computed(() => (d.value.doc.workflow_state === "Nháp" && d.value.history[0] && d.value.history[0].text.startsWith("Từ chối") ? d.value.history[0] : null)),
			ruled: computed(() => d.value.items.some((i) => i.authority_price)),
			setTitle: (el) => (el.value.trim() ? run(() => setValue("NC Price Proposal", props.arg, "title", el.value.trim()), __("Đã đổi tên phương án")) : (el.value = d.value.doc.title)),
			rec, recValid: computed(() => !!rec.value && !!rec.value.no.trim() && !!rec.value.date && Object.values(rec.value.prices).every((v) => readNumber(v) > 0)),
			openRecord: () => ((dlgError.value = ""), (rec.value = { no: "", date: "", from: d.value.doc.apply_from || "", prices: Object.fromEntries(d.value.items.map((i) => [i.name, n0(i.proposed_price)])) })),
			record: async () => {
				const r = rec.value;
				const prices = Object.fromEntries(Object.entries(r.prices).map(([k, v]) => [k, readNumber(v)]));
				if (await run(() => call("normcore.api.price_proposal.record_authority_result", { proposal: props.arg, authority_doc_no: r.no.trim(), authority_doc_date: r.date, prices, apply_from: r.from || null }), __("Đã ghi kết quả phê duyệt: {0}", [what()]), dlgError)) rec.value = null;
			},
			exportXlsx: () => run(() => download("normcore.api.price_proposal.export_price_comparison", { proposal: props.arg })),
			tone: (s) => (s === "Đã duyệt" || s === "Đã được cấp thẩm quyền duyệt" ? "p" : "t"),
			signed: (v) => (v == null ? "—" : (Number(v) > 0 ? "+" : "") + dg(v)),
			diff: (v, pct) => (v == null ? "—" : (Number(v) > 0 ? "+" : "") + dg(v) + " · " + (Number(pct) > 0 ? "+" : "") + n2(pct) + "%"),
			list: computed(() => {
				if (d.value || !data.value) return [];
				const t = q.value.trim().toLowerCase();
				return data.value.filter((r) => (!fState.value || r.workflow_state === fState.value) && (!fCat.value || r.price_category === fCat.value) && (!t || [r.name, r.title, r.costing_run, r.costing_run_label].join(" ").toLowerCase().includes(t)));
			}),
			actions: computed(() => (d.value && !props.readOnly ? d.value.actions : [])),
			canApprove: computed(() => !!d.value && !props.readOnly && d.value.actions.includes("Phê duyệt")),
			below,
			// Thanh dưới nói việc kế tiếp theo trạng thái thật (G44).
			hint: computed(() => {
				const st = d.value.doc.workflow_state;
				const waiting = d.value.confirmations.filter((c) => !c.confirmed_by).map((c) => c.department_name || c.department);
				if (st === "Nháp") return editable.value ? __("Kiểm giá đề xuất, ghi căn cứ cho dòng đã đổi giá, rồi Gửi duyệt.") : __("Tài chính đang soạn phương án này.");
				if (st === "Chờ khoa xác nhận") return __("Chờ trưởng khoa xác nhận: {0}.", [waiting.join(", ") || "—"]);
				if (st === "Chờ phê duyệt") return d.value.actions.includes("Phê duyệt") && d.value.summary.below_cost > ack.value.length ? __("Còn {0} dòng dưới giá thành chưa xem.", [d.value.summary.below_cost - ack.value.length]) : __("Chờ Giám đốc phê duyệt.");
				if (st === "Đã duyệt nội bộ, chờ trình") return __("Chờ kết quả của cấp thẩm quyền: {0}.", [d.value.approval_authority || "—"]);
				return __("Phương án đã xong.");
			}),
			dlgWarnings: computed(() => (d.value && ["Gửi duyệt", "Phê duyệt"].includes(dlg.value) && d.value.summary.below_cost ? [below.value] : [])),
			ask: (a) => {
				reason.value = dlgError.value = "";
				picks.value = [...d.value.my_departments];
				dlg.value = a;
			},
			act: async () => {
				const action = dlg.value;
				const args = { proposal: props.arg, action };
				if (action === "Từ chối") args.reason = reason.value.trim();
				if (action === "Phê duyệt") args.acknowledged_rows = ack.value;
				// Mỗi khoa một lần xác nhận; khoa đã xong thì bỏ khỏi danh sách để thử lại không trùng.
				const send = async () => {
					if (action !== "Xác nhận") return call("normcore.api.price_proposal.apply_action", args);
					for (const department of [...picks.value]) {
						await call("normcore.api.price_proposal.apply_action", { ...args, department, note: reason.value.trim() || null });
						picks.value = picks.value.filter((x) => x !== department);
					}
				};
				if (await run(send, __("Đã {0}: {1}", [action.toLowerCase(), what()]), dlgError)) {
					dlg.value = "";
					ack.value = [];
				}
			},
			setFrom: (v) => run(() => setValue("NC Price Proposal", props.arg, "apply_from", v), __("Đã lưu ngày áp dụng: {0}", [what()])),
			openBasis: (i) => (basis.value = basis.value && basis.value.name === i.name ? null : { name: i.name, price: n0(i.proposed_price), text: i.adjustment_basis || "", service: i.service_name }),
			saveBasis: () =>
				run(async () => {
					const doc = await getDoc("NC Price Proposal", props.arg);
					const row = doc.items.find((x) => x.name === basis.value.name);
					row.proposed_price = num(basis.value.price.replace(/\./g, ""));
					row.adjustment_basis = basis.value.text.trim();
					await save(doc);
				}, __("Đã lưu dòng {0}", [basis.value.service])).then((ok) => ok && (basis.value = null)),
			create: () =>
				run(async () => {
					const r = await call("normcore.api.price_proposal.create_proposal", { costing_run: nw.run, title: nw.title.trim() || null, apply_from: nw.from || null });
					toastNext(__("Đã tạo phương án giá {0}", [r.name]));
					location.hash = "#" + props.screen + "/" + encodeURIComponent(r.name);
				}),
		};
	},
};
</script>
