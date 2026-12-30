<template>
	<section class="card" style="flex:1 1 640px">
		<h2>{{ __("Xử lý yêu cầu") }}</h2>
		<p v-if="note && !dlg" class="note e pre" role="alert">{{ note }}</p>
		<p v-if="!actions.length" class="mut">{{ doc.status === "Mới" || doc.status === "Đã tiếp nhận" ? __("Chỉ trưởng khoa của khoa chủ trì xử lý được yêu cầu này.") : __("Yêu cầu đã xử lý xong.") }}</p>
		<div class="bs">
			<a class="b" :href="recordOf('NC Clinical Procedure', doc.procedure)">{{ __("Xem quy trình") }}</a>
			<a v-if="doc.source_suggestion" class="b" :href="recordOf('NC Adjustment Suggestion', doc.source_suggestion)">{{ __("Mở gợi ý điều chỉnh") }}</a>
			<button v-for="a in actions" :key="a" type="button" class="b" :class="{ p: a === 'Tiếp nhận' }" :disabled="busy" @click="((dlg = a), (reason = note = ''))">{{ __(a) }}</button>
		</div>
		<NcConfirm v-if="dlg" :title="__('{0} yêu cầu', [dlg])" :ok-label="__(dlg)" :identity="{ name: doc.proposed_change, code: name }" :consequence="__(TEXT[dlg])" :valid="dlg !== 'Từ chối' || !!reason.trim()" :busy="busy" :error="note" @close="dlg = ''" @ok="act">
			<label v-if="dlg === 'Từ chối'">{{ __("Lý do") }} *<textarea v-model="reason" rows="3"></textarea></label>
		</NcConfirm>
	</section>
</template>

<script>
import { onMounted, ref } from "vue";
import NcConfirm from "../../components/NcConfirm.vue";
import { call } from "../../api.js";
import { useWork, toastNext } from "../../load.js";
import { recordOf } from "../../routes.js";
import { __ } from "../../i18n.js";

const TEXT = {
	"Tiếp nhận": "Hệ thống tạo phiên bản sửa đổi của quy trình ở Nháp để khoa sửa.",
	"Từ chối": "Người yêu cầu được báo kèm lý do.",
	"Đã thực hiện": "Chỉ đánh dấu được khi phiên bản sửa đổi đã ban hành.",
};
// Dưới form yêu cầu sửa quy trình (UC-007 1c): scenario.change_request_actions, act_on_change_request.
export default {
	name: "ChangeRequest",
	components: { NcConfirm },
	props: { name: { type: String, required: true }, doc: { type: Object, required: true } },
	emits: ["changed"],
	setup(props, { emit }) {
		const boot = window.nc_boot.boot;
		const actions = ref([]);
		const dlg = ref("");
		const reason = ref("");
		const { busy, note, work } = useWork();
		const load = async () => (actions.value = boot.read_only ? [] : await call("normcore.api.scenario.change_request_actions", { name: props.name }));
		onMounted(() => work(load));
		return {
			actions, dlg, reason, busy, note, TEXT, recordOf, __,
			act: async () => {
				const r = await work(() => call("normcore.api.scenario.act_on_change_request", { name: props.name, action: dlg.value, reason: reason.value.trim() || null }), __("Đã xử lý yêu cầu {0}", [props.name]));
				if (!r) return;
				dlg.value = "";
				if (r.revision) {
					toastNext(__("Đã tạo phiên bản sửa đổi {0}", [r.revision]));
					location.hash = "#bs.soan/" + encodeURIComponent(r.revision);
				} else emit("changed");
			},
		};
	},
};
</script>
