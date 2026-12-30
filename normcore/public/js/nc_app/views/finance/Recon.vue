<template>
	<NcScreen :title="physical ? __('Đối soát vật chất và sản lượng') : __('Đối soát chi phí')" :sub="__('So số tính với số thực tế; dòng vượt ngưỡng phải có giải trình rồi mới khóa được lần tính.')" :state="state" :error="error" :read-only="readOnly" @retry="reload">
		<section class="card" style="flex:1 1 100%">
			<div class="tbar"><label>{{ __("Lần tính giá") }}<select v-model="run"><option value="">—</option><option v-if="run && !runs.some((r) => r.name === run)" :value="run">{{ run }}</option><option v-for="r in runs" :key="r.name" :value="r.name">{{ r.title || r.name }} · {{ r.name }} · {{ r.status }}</option></select></label></div>
			<p v-if="note" class="note e pre" role="alert">{{ note }}</p>
			<p v-if="!runs.length" class="mut">{{ __("Chưa có lần tính giá nào đã tính xong.") }}</p>
			<template v-if="d">
				<p>
					<span class="tag" :class="d.status === 'Đã khóa' ? 'p' : 't'">{{ d.status }}</span>
					<span v-if="d.blocked" class="tag w">{{ __("{0} dòng vượt ngưỡng chưa giải trình", [d.blocked]) }}</span><span v-else class="tag p">{{ __("Không còn dòng nào chặn khóa") }}</span>
					{{ physical ? __("Ngưỡng vật chất {0}%, ngưỡng sản lượng {1}%.", [n2(d.material_tolerance), n2(d.volume_tolerance)]) : __("Ngưỡng đối soát {0}%.", [n2(d.tolerance)]) }}
				</p>
				<template v-if="!physical">
					<p v-if="d.partial_scope" class="note w">{{ __("Lần tính chỉ gồm một phần khoa hoặc dịch vụ nên số tính có thể thấp hơn sổ kế toán.") }}</p>
					<ul v-if="d.warnings.length" class="note w"><li v-for="(w, i) in d.warnings" :key="i">{{ w }}</li></ul>
				</template>
				<p v-else-if="!d.available" class="note w">{{ __("Chưa có số xuất kho hoặc số xét nghiệm thực tế để đối soát. Nạp ở Đầu vào, mục Sản lượng cận lâm sàng.") }}</p>
				<div v-for="g in groups" :key="g.key">
					<h2 v-if="g.title">{{ g.title }}</h2>
					<div class="tw"><table class="t">
						<thead><tr><th v-for="c in g.cols" :key="c[0]" :class="c[2] ? 'num' : ''">{{ c[1] }}</th><th>{{ __("Giải trình") }}</th><th v-if="d.can_explain && !readOnly"></th></tr></thead>
						<tbody>
							<template v-for="l in g.rows" :key="l.name">
								<tr :class="{ wa: l.needs_explanation }">
									<td v-for="c in g.cols" :key="c[0]" :class="c[2] ? 'num' : ''"><NcName v-if="c[3]" :name="l[c[3]]" :code="l[c[0]] || '—'" /><template v-else>{{ c[2] ? c[2](l[c[0]]) : l[c[0]] || "—" }}</template></td>
									<td><span v-if="l.needs_explanation" class="tag w">{{ __("Cần giải trình") }}</span><span v-else-if="l.over_tolerance" class="tag">{{ __("Vượt ngưỡng") }}</span> <span class="pre">{{ l.explanation || "" }}</span></td>
									<td v-if="d.can_explain && !readOnly"><button v-if="l.over_tolerance || l.explanation" type="button" class="b s" @click="edit = edit && edit.name === l.name ? null : { name: l.name, text: l.explanation || '' }">{{ l.explanation ? __("Sửa giải trình") : __("Giải trình") }}</button></td>
								</tr>
								<tr v-if="edit && edit.name === l.name"><td :colspan="g.cols.length + 2"><form class="form-grid" @submit.prevent="save">
									<label class="full">{{ __("Giải trình") }} *<textarea v-model="edit.text" rows="3"></textarea></label>
									<div class="bs"><button type="button" class="b" @click="edit = null">{{ __("Hủy") }}</button><button type="submit" class="b p" :disabled="busy || !edit.text.trim()">{{ __("Lưu giải trình") }}</button></div>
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
import { dg, n2, pc } from "../../format.js";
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
		watch(data, (v) => v && v.length && !run.value && (run.value = v[0].name));
		async function load() {
			const want = run.value;
			const r = await call("normcore.api.costing." + (props.physical ? "get_physical_reconciliation" : "get_reconciliation"), { run: want });
			if (want === run.value) d.value = r;
		}
		watch(run, (v) => {
			d.value = edit.value = null;
			note.value = "";
			if (v) work(load);
		}, { immediate: true });
		const groups = computed(() => {
			if (!d.value) return [];
			if (!props.physical)
				return [{ key: "cp", rows: d.value.lines, cols: [["cost_center", __("Trung tâm chi phí"), null, "cost_center_name"], ["category_label", __("Loại chi phí")], ["costed_amount", __("Số tính"), dg], ["accounting_amount", __("Sổ kế toán"), dg], ["variance", __("Chênh lệch"), dg], ["variance_pct", __("Tỷ lệ"), pc], ["remainder", __("Chưa phân bổ hết"), dg]] }];
			const tail = [["calculated_qty", __("Theo định mức"), n2], ["actual_qty", __("Thực tế"), n2], ["diff_qty", __("Chênh lệch"), n2], ["variance_pct", __("Tỷ lệ"), pc]];
			return [
				{ key: "vc", title: __("Vật tư, hóa chất"), rows: d.value.material, cols: [["department", __("Khoa"), null, "department_name"], ["item", __("Mặt hàng"), null, "item_name"], ["norm_uom", __("Đơn vị")], ...tail] },
				{ key: "sl", title: __("Sản lượng"), rows: d.value.volume, cols: [["technical_service", __("Dịch vụ"), null, "service_name"], ["department", __("Khoa"), null, "department_name"], ...tail] },
			];
		});
		return {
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
