<template>
	<section v-if="d && (d.lines.length || (d.can_edit && d.ai_enabled && !readOnly))" class="card" style="flex:1 1 100%">
		<h2>{{ __("AI gợi ý liên kết danh mục") }}</h2>
		<p class="mut">{{ __("AI ghép nguồn lực ghi trong quy trình với mặt hàng, thiết bị trong danh mục. Dòng gợi ý phải được chấp nhận rồi mới xác nhận định mức được.") }}</p>
		<p v-if="note" class="note e pre" role="alert">{{ note }}</p>
		<div v-if="d.lines.length" class="tw"><table class="t">
			<thead><tr><th>{{ __("Dòng") }}</th><th>{{ __("Bước") }}</th><th>{{ __("Ghi trong quy trình") }}</th><th>{{ __("Gợi ý") }}</th><th>{{ __("Thành phần") }}</th><th class="num">{{ __("Độ tin cậy") }}</th><th v-if="edit"></th></tr></thead>
			<tbody><tr v-for="l in d.lines" :key="l.line_id"><td>{{ l.line_id }}</td><td>{{ l.step_id || "—" }}</td><td>{{ l.resource_text || "—" }}</td><td><NcName :name="l.resource_label" :code="l.resource" /></td><td>{{ LABEL[l.component] || l.component }}</td><td class="num">{{ l.ai_confidence }}%</td>
				<td v-if="edit"><div class="acts"><button type="button" class="b s p" :disabled="busy" @click="accept([l.line_id])">{{ __("Chấp nhận") }}</button><button type="button" class="b s" :disabled="busy" @click="reject(l)">{{ __("Bỏ") }}</button></div></td></tr></tbody>
		</table></div>
		<div v-if="edit" class="bs">
			<button v-if="d.ai_enabled" type="button" class="b" :disabled="busy" @click="start">{{ busy ? __("Đang xử lý…") : __("Gợi ý bằng AI") }}</button>
			<button v-if="d.lines.length > 1" type="button" class="b" :disabled="busy" @click="asking = true">{{ __("Chấp nhận tất cả ({0})", [d.lines.length]) }}</button>
		</div>
		<NcConfirm v-if="asking" :title="__('Chấp nhận mọi gợi ý')" :ok-label="__('Chấp nhận')" :consequence="__('{0} dòng nhận nguồn lực AI gợi ý. Mỗi dòng vẫn phải được xác nhận chuyên môn.', [d.lines.length])" :busy="busy" :error="note" @close="asking = false" @ok="acceptAll" />
	</section>
</template>

<script>
import { computed, onMounted, ref } from "vue";
import NcConfirm from "../../components/NcConfirm.vue";
import { COMPONENT_LABEL } from "../../names.js";
import NcName from "../../components/NcName.vue";
import { call } from "../../api.js";
import { useJob, useWork, toast } from "../../load.js";
import { __ } from "../../i18n.js";

// Gợi ý liên kết danh mục cho bộ định mức (FR-AI-007): norm_link.*.
export default {
	name: "LinkAi",
	components: { NcConfirm, NcName },
	props: { normSet: { type: String, required: true }, readOnly: Boolean },
	emits: ["changed"],
	setup(props, { emit }) {
		const d = ref(null);
		const { busy, note, work } = useWork();
		const wait = useJob();
		const api = (m, args) => call("normcore.api.norm_link." + m, { norm_set: props.normSet, ...args });
		const load = async () => (d.value = await api("list_link_suggestions"));
		onMounted(() => load().catch(() => {}));
		const done = async (r) => ((d.value = r && r.lines ? r : await api("list_link_suggestions")), emit("changed"));
		const asking = ref(false);
		const accept = (ids) => work(async () => done(await api("accept_link_suggestions", ids ? { line_ids: ids } : { all: 1 })), __("Đã chấp nhận gợi ý"));
		return {
			d, busy, note, asking, accept, LABEL: COMPONENT_LABEL, __,
			acceptAll: async () => (await accept(null)) && (asking.value = false),
			edit: computed(() => d.value.can_edit && !props.readOnly),
			reject: (l) => work(async () => done(await api("reject_link_suggestion", { line_id: l.line_id })), __("Đã bỏ gợi ý của dòng {0}", [l.line_id])),
			start: () =>
				work(async () => {
					const r = await api("start_link_suggestion");
					if (!r.job_id) return void toast(r.message);
					const st = await wait(() => call("normcore.api.norm_link.get_link_suggestion_status", { job_id: r.job_id }));
					if (!st) return;
					if (st.status !== "done") throw new Error(st.message || __("AI chưa gợi ý được. Thử lại sau."));
					await done();
					toast(__("AI gợi ý {0} dòng", [st.suggested || 0]));
				}),
		};
	},
};
</script>
