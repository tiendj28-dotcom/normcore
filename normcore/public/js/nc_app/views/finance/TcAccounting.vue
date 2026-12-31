<template>
	<NcScreen :title="s ? __('Số liệu kế toán · {0}', [arg]) : __('Số liệu kế toán')" :sub="s ? s.status : __('Nạp tệp, gán loại chi phí, chốt để dùng cho tính giá.')" :state="state" :error="error" :read-only="readOnly" @retry="reload">
		<section v-if="!arg" class="card" style="flex:2 1 560px">
			<div class="tw"><table class="t">
				<thead><tr><th>{{ __("Lần nhập") }}</th><th class="num">{{ __("Năm") }}</th><th>{{ __("Chế độ kế toán") }}</th><th class="num">{{ __("Số dòng") }}</th><th class="num">{{ __("Tổng tiền") }}</th><th class="num">{{ __("Dòng lỗi") }}</th><th>{{ __("Trạng thái") }}</th><th></th></tr></thead>
				<tbody>
					<tr v-for="r in data" :key="r.name"><td>{{ r.name }}</td><td class="num">{{ r.fiscal_year }}</td><td>{{ r.accounting_regime }}</td><td class="num">{{ n0(r.line_count) }}</td><td class="num">{{ dg(r.total_amount) }}</td><td class="num">{{ n0(r.error_count) }}</td><td><span class="tag" :class="r.status === 'Đã chốt' ? 'p' : 't'">{{ r.status }}</span></td>
						<td><a class="b s" :href="'#tc.dv.kt/' + encodeURIComponent(r.name)">{{ __("Mở") }}</a></td></tr>
					<tr v-if="!data.length"><td colspan="8" class="mut">{{ __("Chưa nạp số liệu kế toán lần nào.") }}</td></tr>
				</tbody>
			</table></div>
		</section>
		<section v-if="!arg && !readOnly" class="card" style="flex:1 1 300px">
			<h2>{{ __("Nạp tệp mới") }}</h2>
			<label>{{ __("Năm tài chính") }} *<input v-model.number="nw.year" type="number" min="2000" max="2100" /></label>
			<label>{{ __("Chế độ kế toán") }} *<select v-model="nw.regime"><option v-for="r in REGIMES" :key="r" :value="r">{{ r }}</option></select></label>
			<label>{{ __("Tệp .xlsx") }} *<input type="file" accept=".xlsx" @change="nw.file = $event.target.files[0]" /></label>
			<p><a href="/api/method/normcore.api.accounting.download_template">{{ __("Tải tệp mẫu") }}</a></p>
			<p v-if="note" class="note e pre" role="alert">{{ note }}</p>
			<button type="button" class="b p" :disabled="busy || !nw.file || !nw.year" @click="create">{{ __("Nạp tệp") }}</button>
		</section>
		<template v-if="s">
			<section class="card" style="flex:1 1 100%">
				<p>{{ __("{0} dòng · Tổng {1}", [n0(s.line_count), dg(s.total_amount)]) }}<template v-if="s.excluded_count"> · {{ __("{0} dòng loại trừ", [n0(s.excluded_count)]) }}</template> <span v-if="s.error_count" class="tag e">{{ __("{0} dòng lỗi khi đọc tệp", [n0(s.error_count)]) }}</span> <span v-if="s.unassigned.length" class="tag w">{{ __("{0} dòng chưa gán loại chi phí", [n0(s.unassigned.length)]) }}</span><template v-if="data.doc.source_file"> · <a :href="data.doc.source_file" target="_blank" rel="noopener">{{ __("Mở tệp nguồn") }}</a></template></p>
				<p v-if="note" class="note e pre" role="alert">{{ note }}</p>
				<div v-if="s.errors.length" class="note e"><strong>{{ __("Lỗi khi đọc tệp") }}</strong><ul><li v-for="(e, i) in s.errors" :key="i">{{ typeof e === "string" ? e : e.text || (e.column ? __("Dòng {0}, cột {1}: {2}", [e.row, e.column, e.message]) : __("Dòng {0}: {1}", [e.row, e.message])) }}</li></ul><p v-if="s.error_count > s.errors.length">{{ __("và {0} lỗi khác", [n0(s.error_count - s.errors.length)]) }}</p><p v-if="canEdit">{{ __("Sửa tệp Excel rồi bấm Thay tệp nguồn. Còn dòng lỗi thì chưa chốt được.") }}</p></div>
				<div class="tbar">
					<label>{{ __("Tìm") }}<input v-model="q" type="search" :placeholder="__('Tài khoản hoặc trung tâm chi phí')" /></label>
					<label>{{ __("Xem") }}<select v-model="only"><option value="">{{ __("Mọi dòng") }}</option><option value="un">{{ __("Chưa gán loại chi phí") }}</option><option value="ex">{{ __("Loại trừ") }}</option></select></label>
				</div>
				<div class="tw"><table class="t">
					<thead><tr><th class="num">{{ __("Dòng") }}</th><th>{{ __("Tài khoản") }}</th><th>{{ __("Trung tâm chi phí") }}</th><th class="num">{{ __("Số tiền") }}</th><th>{{ __("Loại chi phí") }}</th><th>{{ __("Lý do sửa") }}</th><th v-if="canEdit"></th></tr></thead>
					<tbody>
						<template v-for="l in lines.slice(start, start + 50)" :key="l.name">
							<tr :class="{ wa: !l.cost_category && !l.is_excluded }"><td class="num">{{ l.idx }}</td><td><NcName :name="l.account_name" :code="l.account_code" /><small v-if="l.labor_item || l.funding_source" class="mut"><br />{{ [l.labor_item, l.funding_source].filter(Boolean).join(" · ") }}</small></td><td>{{ l.cost_center }}</td><td class="num">{{ dg(l.amount) }}</td><td><span v-if="l.is_excluded" class="tag">{{ CAT.EXCLUDED }}</span><span v-else-if="!l.cost_category" class="tag w">{{ __("Chưa gán") }}</span><template v-else>{{ CAT[l.cost_category] }}</template></td><td>{{ l.change_reason || "—" }}<small v-if="l.changed_by" class="mut"> · {{ data.who[l.changed_by] || l.changed_by }}</small></td>
								<td v-if="canEdit"><button type="button" class="b s" @click="edit = { row: l.name, cat: l.is_excluded ? 'EXCLUDED' : l.cost_category || '', why: '' }">{{ __("Sửa") }}</button></td></tr>
							<tr v-if="edit && edit.row === l.name"><td colspan="7"><form class="form-grid" @submit.prevent="saveLine">
								<label>{{ __("Loại chi phí") }} *<select v-model="edit.cat"><option value="">—</option><option v-for="(v, k) in CAT" :key="k" :value="k">{{ v }}</option></select></label>
								<label class="full">{{ __("Lý do sửa") }} *<input v-model="edit.why" type="text" /></label>
								<div class="bs"><button type="button" class="b" @click="edit = null">{{ __("Hủy") }}</button><button type="submit" class="b p" :disabled="busy || !edit.cat || !edit.why.trim()">{{ __("Lưu dòng") }}</button></div>
							</form></td></tr>
						</template>
						<tr v-if="!lines.length"><td colspan="7" class="mut">{{ __("Không có dòng phù hợp.") }}</td></tr>
					</tbody>
				</table></div>
				<NcPager :start="start" :total="lines.length" @go="start = $event" />
			</section>
			<section class="card" style="flex:1 1 100%">
				<h2>{{ __("Tổng theo trung tâm và loại chi phí") }}</h2>
				<p class="mut">{{ s.status === "Đã chốt" ? __("Số đã chốt, dùng cho lần tính giá.") : __("Số tạm tính từ các dòng hiện tại, chưa chốt. Không gồm dòng loại trừ và dòng chưa gán loại.") }}</p>
				<div class="tw"><table class="t"><thead><tr><th>{{ __("Trung tâm chi phí") }}</th><th v-for="c in s.matrix.categories" :key="c" class="num">{{ CAT[c] || c }}</th><th class="num">{{ __("Cộng") }}</th></tr></thead>
					<tbody><tr v-for="r in s.matrix.rows" :key="r.cost_center"><td><NcName :name="r.cost_center_name" :code="r.cost_center" /></td><td v-for="c in s.matrix.categories" :key="c" class="num">{{ dg(r.amounts[c]) }}</td><td class="num"><b>{{ dg(r.total) }}</b></td></tr>
						<tr v-if="s.matrix.rows.length"><td><b>{{ __("Cộng") }}</b></td><td v-for="c in s.matrix.categories" :key="c" class="num"><b>{{ dg(s.matrix.grand.amounts[c]) }}</b></td><td class="num"><b>{{ dg(s.matrix.grand.total) }}</b></td></tr>
						<tr v-else><td :colspan="s.matrix.categories.length + 2" class="mut">{{ __("Chưa có dòng nào đã gán loại chi phí.") }}</td></tr></tbody></table></div>
			</section>
			<NcActivity doctype="NC Accounting Import" :name="arg" />
		</template>
		<NcConfirm v-if="dlg" :title="DLG[dlg][0]" :ok-label="DLG[dlg][1]" :valid="dlg !== 'file' || !!file" :identity="{ name: __('Năm {0}', [data.doc.fiscal_year]), code: arg }" :consequence="DLG[dlg][2]" :busy="busy" :error="dlgError" @close="dlg = ''" @ok="confirmed">
			<label v-if="dlg === 'file'">{{ __("Tệp .xlsx mới") }} *<input type="file" accept=".xlsx" @change="file = $event.target.files[0]" /></label>
		</NcConfirm>
		<template v-if="s" #act>
			<p>{{ s.status === "Đã chốt" ? __("Số liệu đã chốt.") : s.blockers.length ? __("Chưa chốt được: {0}", [s.blockers.join("; ")]) : __("Đủ điều kiện chốt.") }}</p>
			<div class="bs">
				<a class="b" href="#tc.dv.kt">{{ __("Về danh sách") }}</a>
				<template v-if="canEdit">
					<button type="button" class="b" :disabled="busy" @click="remap">{{ __("Gán lại theo bảng ánh xạ") }}</button>
					<button type="button" class="b" :disabled="busy" @click="((dlg = 'file'), (dlgError = ''), (file = null))">{{ __("Thay tệp nguồn") }}</button>
					<button type="button" class="b" :disabled="busy" @click="((dlg = 'reload'), (dlgError = ''))">{{ __("Đọc lại tệp") }}</button>
					<button type="button" class="b p" :disabled="busy || !s.can_finalize" @click="((dlg = 'final'), (dlgError = ''))">{{ __("Chốt số liệu") }}</button>
				</template>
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
import NcActivity from "../../components/NcActivity.vue";
import { call, getDoc, getList, save, setValue } from "../../api.js";
import { uploadPrivate } from "../../upload.js";
import { useLoad, toast, toastNext } from "../../load.js";
import { nameMap } from "../../names.js";
import { dg, n0 } from "../../format.js";
import { __ } from "../../i18n.js";

const CAT = { LABOR: "Nhân công", LABOR_SURGERY: "Phụ cấp phẫu thuật, thủ thuật", LABOR_ONCALL: "Phụ cấp trực", DRUG_SUPPLY: "Thuốc, vật tư", DEPRECIATION: "Khấu hao", UTILITY: "Điện, nước, tiện ích", MANAGEMENT: "Quản lý", EXCLUDED: "Loại trừ" };
const REGIMES = ["Hành chính sự nghiệp", "Doanh nghiệp"];
// tc.dv.kt (SCR-DSK-020; NORM-115 T4): NC Accounting Import; tóm tắt, gán lại, đọc lại, chốt qua normcore.api.accounting.
export default {
	name: "TcAccounting",
	components: { NcScreen, NcConfirm, NcName, NcPager, NcActivity },
	props: { arg: { type: String, default: "" }, readOnly: Boolean },
	setup(props) {
		const { state, data, error, reload, refresh } = useLoad(async () => {
			if (!props.arg) return getList("NC Accounting Import", null, ["name", "fiscal_year", "accounting_regime", "status", "line_count", "total_amount", "error_count"], { order_by: "creation desc" });
			const [doc, sum] = await Promise.all([getDoc("NC Accounting Import", props.arg), call("normcore.api.accounting.get_import_summary", { name: props.arg })]);
			return { doc, sum, who: await nameMap("User", "full_name", doc.lines.map((l) => l.changed_by)) };
		});
		const busy = ref(false);
		const note = ref("");
		const dlg = ref("");
		const dlgError = ref("");
		const edit = ref(null);
		const q = ref("");
		const only = ref("");
		const start = ref(0);
		watch([q, only], () => (start.value = 0));
		const file = ref(null);
		const DLG = {
			final: [__("Chốt số liệu kế toán"), __("Chốt"), __("Các dòng bị khóa và dùng được cho lần tính giá. Sau khi chốt không sửa, không xóa được.")],
			reload: [__("Đọc lại tệp"), __("Đọc lại tệp"), __("Mọi dòng được thay bằng nội dung tệp nguồn; các sửa tay bị bỏ.")],
			file: [__("Thay tệp nguồn"), __("Thay tệp và đọc lại"), __("Mọi dòng được thay bằng nội dung tệp mới; các sửa tay bị bỏ. Năm và chế độ kế toán giữ nguyên.")],
		};
		// Đổi tệp nguồn khi còn Nháp rồi đọc lại; tệp mới không đọc được thì trả về tệp cũ.
		async function swap() {
			const old = data.value.doc.source_file;
			const url = await uploadPrivate(file.value);
			await setValue("NC Accounting Import", props.arg, "source_file", url);
			try {
				return await api("reload_file");
			} catch (e) {
				await setValue("NC Accounting Import", props.arg, "source_file", old);
				throw e;
			}
		}
		const nw = reactive({ year: new Date().getFullYear() - 1, regime: REGIMES[0], file: null });
		const s = computed(() => (props.arg && data.value ? data.value.sum : null));
		async function run(fn, done, errRef) {
			busy.value = true;
			(errRef || note).value = "";
			try {
				const r = await fn();
				if (done) toast(typeof done === "function" ? done(r) : done);
				if (props.arg) await refresh();
				return true;
			} catch (e) {
				(errRef || note).value = (e.messages && e.messages.join("\n")) || e.message;
				return false;
			} finally {
				busy.value = false;
			}
		}
		const api = (m, args) => call("normcore.api.accounting." + m, { name: props.arg, ...args });
		return {
			state, data, error, reload, s, busy, note, dlg, dlgError, edit, q, only, start, nw, file, DLG, CAT, REGIMES, dg, n0, __,
			canEdit: computed(() => !!s.value && !props.readOnly && s.value.status === "Nháp"),
			lines: computed(() => {
				if (!s.value) return [];
				const t = q.value.trim().toLowerCase();
				return data.value.doc.lines.filter((l) => (only.value === "un" ? !l.cost_category && !l.is_excluded : only.value === "ex" ? l.is_excluded : true) && (!t || [l.account_code, l.account_name, l.cost_center].join(" ").toLowerCase().includes(t)));
			}),
			saveLine: async () => {
				const e = edit.value;
				if (await run(() => api("update_line", { row: e.row, cost_category: e.cat, is_excluded: e.cat === "EXCLUDED" ? 1 : 0, change_reason: e.why.trim() }), __("Đã lưu dòng của {0}", [props.arg]))) edit.value = null;
			},
			remap: () => run(() => api("reapply_mapping"), (r) => __("Đã gán lại {0} dòng của {1}", [r.changed, props.arg])),
			confirmed: async () => {
				const kind = dlg.value;
				const done = { final: __("Đã chốt {0}", [props.arg]), reload: __("Đã đọc lại tệp của {0}", [props.arg]), file: __("Đã thay tệp nguồn của {0}", [props.arg]) }[kind];
				if (await run(() => (kind === "file" ? swap() : api(kind === "final" ? "finalize" : "reload_file")), done, dlgError)) dlg.value = "";
			},
			create: () =>
				run(async () => {
					const url = await uploadPrivate(nw.file);
					const doc = await save({ doctype: "NC Accounting Import", fiscal_year: nw.year, accounting_regime: nw.regime, source_file: url });
					toastNext(__("Đã nạp {0}: {1} dòng", [doc.name, doc.line_count]));
					location.hash = "#tc.dv.kt/" + encodeURIComponent(doc.name);
				}),
		};
	},
};
</script>
