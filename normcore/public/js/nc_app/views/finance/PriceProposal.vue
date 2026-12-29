<template>
	<NcScreen :title="title" :sub="sub" :state="state" :error="error" :read-only="readOnly" @retry="reload">
		<section v-if="!arg" class="card" style="flex:1 1 560px">
			<h2>{{ __("Phương án giá") }}</h2>
			<div class="tw">
				<table class="t">
					<thead><tr><th>{{ __("Phương án") }}</th><th>{{ __("Lần tính") }}</th><th>{{ __("Áp dụng từ") }}</th><th>{{ __("Trạng thái") }}</th><th></th></tr></thead>
					<tbody>
						<tr v-for="r in list" :key="r.name"><td>{{ r.title || r.name }}</td><td>{{ r.costing_run }}</td><td>{{ ngay(r.apply_from) }}</td><td><span class="tag" :class="r.workflow_state === 'Đã duyệt' ? 'p' : 't'">{{ r.workflow_state }}</span></td>
							<td><a class="b" :href="'#' + screen + '/' + encodeURIComponent(r.name)">{{ __("Mở") }}</a></td></tr>
						<tr v-if="!list.length"><td colspan="5" class="mut">{{ __("Chưa có phương án giá nào.") }}</td></tr>
					</tbody>
				</table>
			</div>
		</section>
		<section v-else-if="d" class="card" style="flex:1 1 100%">
			<h2>{{ d.doc.title || d.doc.name }} <span class="tag t">{{ d.doc.workflow_state }}</span></h2>
			<p class="mut">{{ d.doc.name }} · {{ d.doc.costing_run }} · {{ __("Áp dụng từ") }} {{ ngay(d.doc.apply_from) }} · {{ d.summary.count }} {{ __("dịch vụ") }}<span v-if="d.summary.below_cost"> · <b>{{ d.summary.below_cost }}</b> {{ __("dòng dưới giá thành") }}</span></p>
			<label v-if="d.doc.workflow_state === 'Nháp' && !readOnly">{{ __("Ngày áp dụng") }} <input type="date" :value="d.doc.apply_from || ''" @change="setFrom($event.target.value)" /></label>
			<p v-if="note" class="note e" role="alert">{{ note }}</p>
			<div class="tw">
				<table class="t">
					<thead><tr><th>{{ __("Dịch vụ") }}</th><th class="num">{{ __("Giá thành") }}</th><th class="num">{{ __("Giá tính") }}</th><th class="num">{{ __("Giá đề xuất") }}</th><th class="num">{{ __("Chênh với giá thành") }}</th><th>{{ __("Ghi chú") }}</th></tr></thead>
					<tbody>
						<tr v-for="i in d.items" :key="i.name">
							<td>{{ i.service_name || i.technical_service }}</td><td class="num">{{ dg(i.full_cost) }}</td><td class="num">{{ dg(i.calculated_price) }}</td><td class="num"><b>{{ dg(i.proposed_price) }}</b></td>
							<td class="num">{{ i.diff_vs_cost == null ? "—" : dg(i.diff_vs_cost) + " · " + n2(i.diff_vs_cost_pct) + "%" }}</td>
							<td>
								<span v-if="i.below_cost && i.below_cost_reason === 'rounding'" class="tag w">{{ __("Dưới giá thành do làm tròn (−{0})", [dg(i.below_cost_gap)]) }}</span>
								<span v-else-if="i.below_cost" class="tag e">{{ __("Dưới giá thành") }}</span>
								<label v-if="i.below_cost && canApprove"><input v-model="ack" type="checkbox" :value="i.name" /> {{ __("Tôi đã xem dòng này") }}</label>
								<span v-if="i.needs_basis" class="tag w">{{ __("Cần căn cứ") }}</span>
							</td>
						</tr>
					</tbody>
				</table>
			</div>
		</section>
		<template #act>
			<p>{{ !d ? __("Chọn một phương án giá.") : actions.length ? __("Bước tiếp theo của phương án này.") : __("Bạn không có thao tác nào ở trạng thái này.") }}</p>
			<div class="bs">
				<a class="b" href="#" @click.prevent="back">{{ __("Đổi phương án") }}</a>
				<template v-for="a in actions" :key="a">
					<button v-if="a === 'Từ chối'" type="button" class="b" :disabled="busy" @click="rejecting = true">{{ __(a) }}</button>
					<button v-else type="button" class="b p" :disabled="busy || (a === 'Phê duyệt' && d.summary.below_cost > ack.length)" @click="act(a)">{{ __(a) }}</button>
				</template>
			</div>
		</template>
		<NcDialog v-if="rejecting" :title="__('Từ chối phương án giá')" :ok-label="__('Từ chối')" :valid="!!reason.trim()" :busy="busy" :error="dlgError" @close="rejecting = false" @ok="act('Từ chối', reason)">
			<label>{{ __("Lý do (bắt buộc)") }}<textarea v-model="reason" rows="3"></textarea></label>
		</NcDialog>
	</NcScreen>
</template>

<script>
import { computed, ref } from "vue";
import NcScreen from "../../components/NcScreen.vue";
import NcDialog from "../../components/NcDialog.vue";
import { call, getList, setValue } from "../../api.js";
import { useLoad, toast } from "../../load.js";
import { dg, n2, ngay } from "../../format.js";
import { __ } from "../../i18n.js";

// tc.gia.pa (SCR-DSK-027): price_proposal.get_proposal; hành động do server trả (actions) → price_proposal.apply_action.
// Phê duyệt: dòng dưới giá thành phải tick riêng (acknowledged_rows). Không tính giá ở client.
export default {
	name: "PriceProposal",
	components: { NcScreen, NcDialog },
	props: { arg: { type: String, default: "" }, screen: { type: String, default: "tc.gia.pa" }, readOnly: Boolean },
	setup(props) {
		const { state, data, error, reload } = useLoad(() =>
			props.arg
				? call("normcore.api.price_proposal.get_proposal", { proposal: props.arg })
				: getList("NC Price Proposal", null, ["name", "title", "costing_run", "apply_from", "workflow_state"], { order_by: "modified desc" })
		);
		const ack = ref([]);
		const busy = ref(false);
		const note = ref("");
		const dlgError = ref("");
		const rejecting = ref(false);
		const reason = ref("");
		const d = computed(() => (props.arg ? data.value : null));
		async function act(action, why) {
			busy.value = true;
			note.value = dlgError.value = "";
			try {
				const args = { proposal: props.arg, action };
				if (why) args.reason = why;
				if (action === "Phê duyệt") args.acknowledged_rows = ack.value;
				if (action === "Xác nhận" && d.value.my_departments.length) args.department = d.value.my_departments[0].department || d.value.my_departments[0];
				await call("normcore.api.price_proposal.apply_action", args);
				toast(__("Đã {0}", [action.toLowerCase()]));
				rejecting.value = false;
				reason.value = "";
				ack.value = [];
				await reload();
			} catch (e) {
				(rejecting.value ? dlgError : note).value = e.message;
			} finally {
				busy.value = false;
			}
		}
		return {
			state, error, reload, d, ack, busy, note, dlgError, rejecting, reason, act,
			list: computed(() => (!props.arg && data.value ? data.value : [])),
			actions: computed(() => (d.value && !props.readOnly ? d.value.actions : [])),
			canApprove: computed(() => !!d.value && !props.readOnly && d.value.actions.includes("Phê duyệt")),
			setFrom: async (v) => {
				try {
					await setValue("NC Price Proposal", props.arg, "apply_from", v);
					toast(__("Đã lưu ngày áp dụng"));
					await reload();
				} catch (e) {
					note.value = e.message;
				}
			},
			title: computed(() => __("Phương án giá")),
			sub: computed(() => (props.arg ? __("Duyệt từng dòng; dòng dưới giá thành phải tick riêng.") : __("Chọn một phương án giá."))),
			back: () => (location.hash = "#" + props.screen),
			dg, n2, ngay, __,
		};
	},
};
</script>
