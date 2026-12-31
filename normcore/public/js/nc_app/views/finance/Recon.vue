<template>
	<NcScreen :title="physical ? __('Đối soát vật chất và sản lượng') : __('Đối soát chi phí')" :sub="__('So số tính với số thực tế; dòng vượt ngưỡng phải có giải trình rồi mới khóa được lần tính.')" :state="state" :error="error" :read-only="readOnly" @retry="reload">
		<section class="card" style="flex:1 1 100%">
			<div class="tbar"><label>{{ __("Lần tính giá") }}<select v-model="run"><option value="">—</option><option v-if="run && !runs.some((r) => r.name === run)" :value="run">{{ run }}</option><option v-for="r in runs" :key="r.name" :value="r.name">{{ r.title || r.name }} · {{ r.name }} · {{ r.status }}</option></select></label></div>
			<p v-if="note" class="note e pre" role="alert">{{ note }}</p>
			<p v-if="!runs.length && !d" class="mut">{{ __("Chưa có lần tính giá nào đã tính xong.") }}</p>
			<template v-if="d">
				<p>
					<span class="tag" :class="d.status === 'Đã khóa' ? 'p' : 't'">{{ d.status }}</span>
					<span v-if="d.blocked" class="tag w">{{ __("{0} dòng vượt ngưỡng hoặc chưa đối soát, chưa giải trình", [d.blocked]) }}</span><span v-else class="tag p">{{ __("Không còn dòng nào chặn khóa") }}</span>
					{{ physical ? __("Ngưỡng vật chất {0}%, ngưỡng sản lượng {1}%.", [n2(d.material_tolerance), n2(d.volume_tolerance)]) : __("Ngưỡng đối soát {0}%.", [n2(d.tolerance)]) }}
				</p>
				<template v-if="!physical">
					<p v-if="d.partial_scope" class="note w">{{ __("Lần tính chỉ gồm một phần khoa hoặc dịch vụ nên số tính có thể thấp hơn sổ kế toán.") }}</p>
					<ul v-if="d.warnings.length" class="note w"><li v-for="(w, i) in d.warnings" :key="i">{{ w }}</li></ul>
					<p v-if="!d.include_depreciation" class="note">{{ __("Loại giá của lần tính không kết cấu khấu hao nên khấu hao không có trong số tính.") }}</p>
					<p class="mut">{{ __("Số tính của nhân công, khấu hao, điện nước thấp hơn sổ kế toán là bình thường, vì phần gián tiếp đi qua phân bổ cấp 2. Chi phí quản lý không đối soát.") }}</p>
					<p class="note" :class="{ w: d.physical.material_blocked }"><template v-if="d.physical.available">{{ __("Đối soát vật chất: {0} dòng cần giải trình, {1} dòng chưa đối soát được, {2} cảnh báo sản lượng.", [d.physical.material_blocked, d.physical.unreconciled, d.physical.volume_warnings]) }}</template><template v-else>{{ __("Kịch bản sản lượng của lần tính không có đối soát vật chất.") }}</template> <a :href="'#tc.ds.vc/' + encodeURIComponent(run)">{{ __("Mở đối soát vật chất") }}</a></p>
				</template>
				<template v-else>
					<p v-if="!d.available" class="note w">{{ __("Đối soát vật chất và sản lượng chỉ lập cho kịch bản \"Thực tế 12 tháng\"; lần tính này dùng \"{0}\".", [d.scenario]) }}</p>
					<p v-else-if="!d.material.length && !d.volume.length" class="note">{{ __("Lần tính không có dịch vụ cận lâm sàng để đối soát.") }}</p>
					<template v-else>
						<p v-if="lacking.length" class="note w">{{ __("Chưa có số xuất kho của khoa: {0}. Nạp số xuất kho rồi tính lại, hoặc xác nhận chưa đối soát kèm lý do ở dòng của khoa.", [lacking.join(", ")]) }}</p>
						<p v-if="volumeWarn" class="note">{{ __("{0} dòng sản lượng vượt ngưỡng. Đây là cảnh báo, không chặn khóa.", [volumeWarn]) }}</p>
						<p class="mut">{{ __("Lượng theo định mức = định mức × k × số kết quả (cộng dòng theo ống, mẻ, ngày, kỳ và nội kiểm). Số xuất kho được quy về đơn vị định mức.") }}</p>
					</template>
				</template>
				<div class="tbar">
					<label>{{ physical ? __("Khoa") : __("Trung tâm chi phí") }}<select v-model="place"><option value="">{{ __("Tất cả") }}</option><option v-for="p in places" :key="p[0]" :value="p[0]">{{ p[1] }}</option></select></label>
					<label><input v-model="only" type="checkbox" /> {{ physical ? __("Chỉ dòng cần chú ý") : __("Chỉ dòng vượt ngưỡng") }}</label>
					<button v-if="canExport" type="button" class="b" :disabled="busy" @click="excel">{{ __("Tải Excel") }}</button>
				</div>
				<div v-for="g in groups" :key="g.key">
					<h2 v-if="g.title">{{ g.title }}</h2>
					<div class="tw"><table class="t">
						<thead><tr><th v-for="c in g.cols" :key="c[0]" :class="c[2] ? 'num' : ''">{{ c[1] }}</th><th>{{ __("Giải trình") }}</th><th v-if="d.can_explain && !readOnly"></th></tr></thead>
						<tbody>
							<template v-for="l in g.rows" :key="l.name">
								<tr :class="{ wa: l.needs_explanation }">
									<td v-for="c in g.cols" :key="c[0]" :class="c[2] ? 'num' : ''"><NcName v-if="c[3]" :name="l[c[3]]" :code="l[c[0]] || '—'" /><template v-else>{{ c[2] ? c[2](l[c[0]]) : l[c[0]] || "—" }}</template></td>
									<td><span v-if="l.needs_explanation" class="tag w">{{ __("Cần giải trình") }}</span><span v-else-if="l.over_tolerance && !l.display_only" class="tag">{{ __("Vượt ngưỡng") }}</span><span v-else-if="l.display_only" class="tag">{{ __("Chỉ để xem, không chặn khóa") }}</span><span v-else-if="l.below_books" class="tag t">{{ __("Thấp hơn sổ, đã phân bổ gián tiếp") }}</span> <span v-if="l.recon_status === OPEN" class="tag">{{ OPEN }}</span> <span class="pre">{{ l.explanation || "" }}</span></td>
									<td v-if="d.can_explain && !readOnly"><button type="button" class="b s" @click="edit = edit && edit.name === l.name ? null : { name: l.name, text: l.explanation || '', must: must(l) }">{{ actOf(l) }}</button></td>
								</tr>
								<tr v-if="edit && edit.name === l.name"><td :colspan="g.cols.length + 2"><form class="form-grid" @submit.prevent="save">
									<label class="full">{{ edit.must ? __("Giải trình (bắt buộc)") : __("Ghi chú (không bắt buộc)") }}<textarea v-model="edit.text" rows="3"></textarea></label>
									<div class="bs"><button type="button" class="b" @click="edit = null">{{ __("Hủy") }}</button><button type="submit" class="b p" :disabled="busy || (edit.must && !edit.text.trim())">{{ __("Lưu giải trình") }}</button></div>
								</form></td></tr>
							</template>
							<tr v-if="!g.rows.length"><td :colspan="g.cols.length + 2" class="mut">{{ __("Không có dòng nào.") }}</td></tr>
						</tbody>
					</table></div>
				</div>
				<div class="bs">
					<a class="b" :href="'#tc.tg.kq/' + encodeURIComponent(run)">{{ __("Mở lần tính") }}</a>
					<button v-if="d.status === 'Đã tính' && !readOnly" type="button" class="b p" :disabled="busy || !d.can_lock" @click="((locking = true), (lockError = ''))">{{ __("Khóa lần tính") }}</button>
				</div>
			</template>
		</section>
		<NcConfirm v-if="locking" :title="__('Khóa lần tính')" :ok-label="__('Khóa lần tính')" :identity="{ name: (runs.find((r) => r.name === run) || {}).title, code: run }" :consequence="__('Số liệu được giữ nguyên và khóa. Sau khi khóa không chạy lại, không sửa được.')" :busy="busy" :error="lockError" @close="locking = false" @ok="lock" />
	</NcScreen>
</template>

<script>
import { computed, ref, watch } from "vue";
import NcScreen from "../../components/NcScreen.vue";
import NcConfirm from "../../components/NcConfirm.vue";
import NcName from "../../components/NcName.vue";
import { call, getList } from "../../api.js";
import { useLoad, useWork, toast } from "../../load.js";
import { download } from "../../upload.js";
import { dg, n2, nq, pc } from "../../format.js";
import { __ } from "../../i18n.js";

// tc.ds.cp, tc.ds.vc /<lần tính> (SCR-DSK-024, 038; NORM-115 T61): đối soát, ghi giải trình, khóa. Mọi số do API trả.
export default {
	name: "Recon",
	components: { NcScreen, NcConfirm, NcName },
	props: { arg: { type: String, default: "" }, physical: Boolean, readOnly: Boolean },
	setup(props) {
		const { state, data, error, reload } = useLoad(() => getList("NC Costing Run", { status: ["in", ["Đã tính", "Đã khóa"]] }, ["name", "title", "status"], { order_by: "modified desc", limit_page_length: 0 }));
		const runs = computed(() => data.value || []);
		const run = ref(props.arg);
		const d = ref(null);
		const edit = ref(null);
		const locking = ref(false);
		const lockError = ref("");
		const { busy, note, work } = useWork();
		const place = ref("");
		const only = ref(false);
		const canExport = ref(false);
		const OPEN = "Chưa đối soát";
		const LINE = "NC Reconciliation Line";
		call("normcore.api.nc_data.get_list_spec", { doctype: LINE }).then((r) => (canExport.value = !!r.can_export), () => {}); // không đọc được quyền thì ẩn nút
		const key = props.physical ? "department" : "cost_center";
		const pick = (rows) => rows.filter((l) => (!place.value || l[key] === place.value) && (!only.value || l.over_tolerance || (props.physical && (l.needs_explanation || l.recon_status === OPEN))));
		// Dòng sản lượng chỉ là cảnh báo: không bắt giải trình (FR-COST-029).
		const must = (l) => ("technical_service" in l ? false : !!l.over_tolerance || l.recon_status === OPEN);
		watch(data, (v) => v && v.length && !run.value && (run.value = v[0].name));
		async function load() {
			const want = run.value;
			const r = await call("normcore.api.costing." + (props.physical ? "get_physical_reconciliation" : "get_reconciliation"), { run: want });
			if (want === run.value) d.value = r;
		}
		watch(run, (v) => {
			d.value = edit.value = null;
			note.value = place.value = "";
			if (v) work(load);
		}, { immediate: true });
		const groups = computed(() => {
			if (!d.value) return [];
			if (!props.physical)
				return [{ key: "cp", rows: pick(d.value.lines), cols: [["cost_center", __("Trung tâm chi phí"), null, "cost_center_name"], ["category_label", __("Loại chi phí")], ["costed_amount", __("Số tính"), dg], ["accounting_amount", __("Sổ kế toán"), dg], ["variance", __("Chênh lệch"), dg], ["variance_pct", __("Tỷ lệ"), pc], ["remainder", __("Chưa phân bổ hết"), dg]] }];
			const tail = [["calculated_qty", __("Theo định mức"), nq], ["actual_qty", __("Thực tế"), nq], ["diff_qty", __("Chênh lệch"), nq], ["variance_pct", __("Tỷ lệ"), pc]];
			return [
				{ key: "vc", title: __("Vật tư, hóa chất"), rows: pick(d.value.material), cols: [["department", __("Khoa"), null, "department_name"], ["item", __("Mặt hàng"), null, "item_name"], ["norm_uom", __("Đơn vị")], ...tail] },
				{ key: "sl", title: __("Sản lượng"), rows: pick(d.value.volume), cols: [["technical_service", __("Dịch vụ"), null, "service_name"], ["department", __("Khoa"), null, "department_name"], ...tail] },
			];
		});
		return {
			place, only, canExport, OPEN, must,
			places: computed(() => {
				const rows = props.physical ? [...d.value.material, ...d.value.volume] : d.value.lines;
				return [...new Map(rows.map((l) => [l[key], l[key + "_name"] || l[key]]))].filter((p) => p[0]);
			}),
			lacking: computed(() => [...new Set(d.value.material.filter((l) => l.recon_status === OPEN && !l.item).map((l) => l.department_name || l.department))]),
			volumeWarn: computed(() => d.value.volume.filter((l) => l.over_tolerance).length),
			actOf: (l) => (l.explanation ? __("Sửa giải trình") : l.recon_status === OPEN ? __("Xác nhận chưa đối soát") : must(l) ? __("Giải trình") : __("Ghi chú")),
			excel: () =>
				work(() =>
					download("normcore.api.nc_data.export_xlsx", {
						doctype: LINE,
						fields: props.physical ? ["recon_type", "department", "item", "technical_service", "calculated_qty", "actual_qty", "variance_pct", "over_tolerance", "recon_status", "explanation"] : ["cost_center", "cost_category", "costed_amount", "accounting_amount", "variance", "variance_pct", "over_tolerance", "explanation"],
						filters: { costing_run: run.value, recon_type: ["in", props.physical ? ["Vật chất", "Sản lượng"] : ["Tài chính", ""]], ...(place.value ? { [key]: place.value } : {}), ...(only.value && !props.physical ? { over_tolerance: 1 } : {}) },
					})
				),
			state, error, reload, runs, run, d, edit, busy, note, groups, locking, lockError, n2, __,
			save: () =>
				work(async () => {
					await call("normcore.api.costing.save_explanation", { line: edit.value.name, explanation: edit.value.text.trim() });
					edit.value = null;
					await load();
				}, __("Đã lưu giải trình")),
			lock: async () => {
				lockError.value = "";
				busy.value = true;
				try {
					await call("normcore.api.costing.lock_run", { run: run.value });
					locking.value = false;
					toast(__("Đã khóa lần tính: {0}", [run.value]));
					await reload();
					await load();
				} catch (e) {
					lockError.value = e.message;
				} finally {
					busy.value = false;
				}
			},
		};
	},
};
</script>
