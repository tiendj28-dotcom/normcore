<template>
	<NcScreen :title="title" :sub="sub" :state="state" :error="error" :read-only="readOnly" @retry="reload">
		<section v-if="!arg" class="card" style="flex:1 1 560px">
			<h2>{{ __("Chọn bộ định mức") }}</h2>
			<div class="tw">
				<table class="t">
					<thead><tr><th>{{ __("Bộ định mức") }}</th><th>{{ __("Dịch vụ") }}</th><th>{{ __("Khoa") }}</th><th>{{ __("Trạng thái") }}</th><th></th></tr></thead>
					<tbody>
						<tr v-for="r in list" :key="r.name"><td>{{ r.name }}</td><td>{{ r.technical_service }}</td><td>{{ r.department }}</td><td><span class="tag" :class="r.status === 'Đã khóa' ? 'p' : ''">{{ r.status }}</span></td>
							<td><a class="b" :href="'#' + screen + '/' + encodeURIComponent(r.name)">{{ __("Mở") }}</a></td></tr>
						<tr v-if="!list.length"><td colspan="5" class="mut">{{ __("Chưa có bộ định mức nào.") }}</td></tr>
					</tbody>
				</table>
			</div>
		</section>
		<template v-else-if="d">
			<section class="card" style="flex:1 1 100%">
				<h2>{{ d.doc.technical_service_name }} · {{ d.doc.technical_service }} <span class="tag" :class="d.doc.status === 'Đã khóa' ? 'p' : ''">{{ d.doc.status }}</span></h2>
				<p class="mut">{{ d.doc.name }} · {{ d.doc.department }} · {{ __("Tổng chi phí tạm tính") }}: <b>{{ dg(d.summary.total) }}</b></p>
				<p v-if="note" class="note e" role="alert">{{ note }}</p>
				<p v-for="w in d.warnings" :key="w" class="note w">{{ w }}</p>
				<div v-for="g in d.groups" :key="g.step_id" class="tw">
					<h3>{{ g.step_id }} · {{ g.title }} <span class="mut">({{ dg(g.total) }})</span></h3>
					<table class="t">
						<thead><tr><th>{{ __("Nguồn lực") }}</th><th class="num">{{ __("Định mức") }}</th><th>{{ __("Đơn vị") }}</th><th class="num">{{ __("Hao hụt (%)") }}</th><th class="num">{{ __("Đơn giá") }}</th><th class="num">{{ __("Thành tiền") }}</th><th>{{ __("Xác nhận") }}</th></tr></thead>
						<tbody>
							<tr v-for="l in g.lines" :key="l.line_id">
								<td>{{ l.resource_label }}</td>
								<td class="num">
									<input v-if="canEdit" :aria-label="__('Định mức')" type="number" step="any" :value="l.hospital_qty" @change="saveQty(l, $event.target.value)" style="width:90px" />
									<span v-else>{{ n2(l.hospital_qty) }}</span>
								</td>
								<td>{{ l.uom }}</td><td class="num">{{ n2(l.wastage_rate) }}</td>
								<td class="num">{{ l.cost ? dg(l.cost.rate) : "" }}</td><td class="num">{{ l.cost ? dg(l.cost.amount) : "" }}</td>
								<td class="nw">
									<span v-if="l.confirmed_by" class="tag p">{{ __("Đã xác nhận") }}</span>
									<button v-else-if="canConfirm" type="button" class="b" :disabled="busy" @click="confirmLine(l)">{{ __("Xác nhận dòng") }}</button>
									<span v-else class="tag">{{ __("Chưa xác nhận") }}</span>
								</td>
							</tr>
						</tbody>
					</table>
				</div>
				<p v-if="d.blockers.length" class="note">{{ __("Còn {0} dòng chưa đủ điều kiện xác nhận chuyên môn.", [d.blockers.length]) }}</p>
			</section>
		</template>
		<NcConfirm v-if="confirm" :title="__('Xác nhận chuyên môn')" :ok-label="__('Xác nhận chuyên môn')" :identity="confirm.identity" :consequence="__('Bộ định mức chuyển cho Tài chính khóa. Khoa không sửa được nữa.')" :warnings="confirm.warnings" :busy="busy" @close="confirm = null" @ok="doConfirmSet" />
		<template #act>
			<p>{{ hint }}</p>
			<div class="bs">
				<a class="b" href="#" @click.prevent="back">{{ __("Đổi bộ định mức") }}</a>
				<button v-if="canConfirm" type="button" class="b p" :disabled="busy || (d && d.blockers.length > 0)" @click="confirmSet">{{ __("Xác nhận chuyên môn") }}</button>
			</div>
		</template>
	</NcScreen>
</template>

<script>
import { computed, ref } from "vue";
import NcScreen from "../../components/NcScreen.vue";
import NcConfirm from "../../components/NcConfirm.vue";
import { lockWarningLines } from "../../warnings.js";
import { call, getList } from "../../api.js";
import { useLoad, toast } from "../../load.js";
import { dg, n2 } from "../../format.js";
import { __ } from "../../i18n.js";

// bs.dm, tk.dm, xn.dm (SCR-DSK-013, 014): norm.get_norm_set; sửa ô → norm.save_line; xác nhận → confirm_line, confirm_set.
// Tiền tạm tính lấy nguyên từ server; client không nhân, không cộng.
export default {
	name: "NormSet",
	components: { NcScreen, NcConfirm },
	props: { arg: { type: String, default: "" }, screen: { type: String, default: "bs.dm" }, readOnly: Boolean, confirmMode: Boolean },
	setup(props) {
		const { state, data, error, reload } = useLoad(() =>
			props.arg
				? call("normcore.api.norm.get_norm_set", { name: props.arg })
				: getList("NC Norm Set", null, ["name", "technical_service", "department", "status"], { order_by: "modified desc" })
		);
		const busy = ref(false);
		const note = ref("");
		const confirm = ref(null);
		const d = computed(() => (props.arg ? data.value : null));
		const draft = computed(() => !!d.value && d.value.doc.status === "Nháp");
		async function run(fn, done) {
			busy.value = true;
			note.value = "";
			try {
				await fn();
				if (done) toast(done);
			} catch (e) {
				note.value = e.message;
			} finally {
				busy.value = false;
				await reload();
			}
		}
		return {
			state, error, reload, d, busy, note,
			list: computed(() => (!props.arg && data.value ? data.value : [])),
			canEdit: computed(() => draft.value && !props.readOnly && !props.confirmMode),
			canConfirm: computed(() => draft.value && !props.readOnly && props.confirmMode),
			title: computed(() => (props.confirmMode ? __("Xác nhận định mức") : __("Định mức"))),
			sub: computed(() => (props.confirmMode ? __("Xác nhận từng dòng rồi xác nhận chuyên môn cả bộ.") : __("Sửa định mức từng dòng ở bộ Nháp."))),
			hint: computed(() => {
				if (!props.arg) return __("Chọn một bộ định mức.");
				if (!d.value) return "";
				const st = d.value.doc.status;
				if (st === "Nháp") return d.value.blockers.length ? __("Còn {0} dòng chưa xác nhận.", [d.value.blockers.length]) : __("Bộ định mức đủ điều kiện xác nhận chuyên môn.");
				if (st === "Đã xác nhận chuyên môn") return __("Đã xác nhận chuyên môn — chờ Tài chính khóa.");
				return __("Bộ định mức {0}.", [st.toLowerCase()]);
			}),
			saveQty: (l, v) => run(() => call("normcore.api.norm.save_line", { norm_set: props.arg, line_id: l.line_id, values: { hospital_qty: Number(v) } }), __("Đã lưu dòng {0}", [l.line_id])),
			confirmLine: (l) => run(() => call("normcore.api.norm.confirm_line", { norm_set: props.arg, line_id: l.line_id }), __("Đã xác nhận dòng {0}", [l.line_id])),
			confirm,
			confirmSet: async () => {
				try {
					const w = await call("normcore.api.norm_warnings.get_lock_warnings", { norm_set: props.arg });
					const doc = d.value.doc;
					confirm.value = { warnings: lockWarningLines(w), identity: { name: doc.technical_service_name, code: doc.name, sub: [doc.department, "v" + doc.version_no].join(" · ") } };
				} catch (e) {
					note.value = e.message;
				}
			},
			doConfirmSet: async () => {
				const name = confirm.value.identity;
				await run(() => call("normcore.api.norm.confirm_set", { norm_set: props.arg }), __("Đã xác nhận chuyên môn: {0} · {1}", [name.name, name.code]));
				confirm.value = null;
			},
			back: () => (location.hash = "#" + props.screen),
			dg, n2, __,
		};
	},
};
</script>
