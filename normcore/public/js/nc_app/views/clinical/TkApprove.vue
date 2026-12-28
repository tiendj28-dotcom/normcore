<template>
	<NcScreen :title="title" :sub="__('Việc đang chờ bạn quyết định.')" :state="state" :error="error" :read-only="readOnly" @retry="reload">
		<section class="card" style="flex:1 1 560px">
			<p v-if="note" class="note e" role="alert">{{ note }}</p>
			<div class="tw">
				<table class="t">
					<thead><tr><th>{{ __("Quy trình") }}</th><th>{{ __("Dịch vụ") }}</th><th>{{ __("Trạng thái") }}</th><th></th></tr></thead>
					<tbody>
						<tr v-for="c in cards" :key="c.name">
							<td>{{ c.name }} · v{{ c.version_no }}</td><td>{{ c.service_name }}</td>
							<td><span class="tag" :class="c.overdue ? 'w' : 't'">{{ c.state }}{{ c.overdue ? " · " + __("Quá hạn") : "" }}</span></td>
							<td class="nw">
								<a class="b" :href="'#bs.soan/' + c.name">{{ __("Xem") }}</a>
								<template v-if="!readOnly">
									<button type="button" class="b p" @click="act(c, 'Đồng ý')">{{ __("Đồng ý") }}</button>
									<button type="button" class="b" @click="ask(c)">{{ __("Từ chối") }}</button>
								</template>
							</td>
						</tr>
						<tr v-if="!cards.length"><td colspan="4" class="mut">{{ __("Không có quy trình nào chờ bạn duyệt.") }}</td></tr>
					</tbody>
				</table>
			</div>
		</section>
		<NcDialog v-if="rejecting" :title="__('Từ chối quy trình')" :ok-label="__('Từ chối')" :valid="!!reason.trim()" :busy="busy" :error="dlgError" @close="rejecting = null" @ok="act(rejecting, 'Từ chối', reason)">
			<label>{{ __("Lý do (bắt buộc)") }}<textarea v-model="reason" rows="3"></textarea></label>
		</NcDialog>
	</NcScreen>
</template>

<script>
import { computed, ref } from "vue";
import NcScreen from "../../components/NcScreen.vue";
import NcDialog from "../../components/NcDialog.vue";
import { call } from "../../api.js";
import { useLoad, toast } from "../../load.js";
import { __ } from "../../i18n.js";

// tk.duyet (SCR-DSK-001, 010): đọc procedure_hub.get_tasks; Đồng ý/Từ chối qua procedure_workflow.apply_action (TD 2.4 mục 3).
export default {
	name: "TkApprove",
	components: { NcScreen, NcDialog },
	props: { readOnly: Boolean },
	setup() {
		const { state, data, error, reload } = useLoad(() => call("normcore.api.procedure_hub.get_tasks"));
		const rejecting = ref(null);
		const reason = ref("");
		const busy = ref(false);
		const note = ref("");
		const dlgError = ref("");
		async function act(card, action, why) {
			busy.value = true;
			note.value = dlgError.value = "";
			try {
				await call("normcore.api.procedure_workflow.apply_action", { procedure: card.name, action, reason: why || null });
				toast(__("Đã {0}: {1}", [action.toLowerCase(), card.name]));
				rejecting.value = null;
				reason.value = "";
				await reload();
			} catch (e) {
				(rejecting.value ? dlgError : note).value = e.message;
			} finally {
				busy.value = false;
			}
		}
		const cards = computed(() => (data.value ? data.value.cards.filter((c) => c.kind === "approve") : []));
		const title = computed(() => (cards.value.length ? __("{0} quy trình chờ bạn quyết định", [cards.value.length]) : __("Cần quyết định")));
		const ask = (c) => ((rejecting.value = c), (reason.value = ""));
		return { state, error, reload, cards, title, rejecting, reason, busy, note, dlgError, act, ask, __ };
	},
};
</script>
