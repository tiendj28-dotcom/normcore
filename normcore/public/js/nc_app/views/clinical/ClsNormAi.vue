<template>
	<section v-if="d && (d.rows.length || (d.can_edit && d.ai_enabled && !readOnly))" class="card" style="flex:1 1 100%">
		<h2>{{ __("AI gợi ý định mức từ tài liệu") }}</h2>
		<p class="mut">{{ __("AI đọc hướng dẫn sử dụng hóa chất, thiết bị đã nạp vào thư viện và đề xuất lượng hóa chất, tần suất chuẩn máy, nội kiểm. Mỗi dòng nêu nguồn.") }}</p>
		<p v-if="note" class="note e pre" role="alert">{{ note }}</p>
		<div class="tbar"><label>{{ __("Xem") }}<select v-model="status"><option value="Đề xuất">{{ __("Chờ xử lý") }}</option><option value="all">{{ __("Tất cả") }}</option></select></label></div>
		<div class="tw"><table class="t">
			<thead><tr><th>{{ __("Loại") }}</th><th>{{ __("Mặt hàng, thiết bị") }}</th><th class="num">{{ __("Giá trị") }}</th><th>{{ __("Nguồn") }}</th><th></th></tr></thead>
			<tbody>
				<tr v-for="r in d.rows" :key="r.name">
					<td>{{ r.suggestion_type }}<br /><span v-if="r.status !== 'Đề xuất'" class="tag">{{ r.status }}</span></td>
					<td><NcName :name="r.resource_label || r.resource_text" :code="r.resource || ''" /><span v-if="r.not_in_catalog" class="tag w">{{ __("Chưa có trong danh mục") }}</span></td>
					<td class="num">{{ r.value == null ? "—" : q4(r.value) }} {{ r.uom || "" }}</td>
					<td><span class="tag" :class="r.relation === 'Theo hướng dẫn' ? 'p' : 'w'">{{ r.relation === "Theo hướng dẫn" ? __("Theo hướng dẫn") : __("Chưa có căn cứ") }}</span> <a v-if="r.legal_section" :href="recordOf('NC Legal Section', r.legal_section)" target="_blank" rel="noopener">{{ [r.doc_number || r.doc_title, r.section_no && __("mục {0}", [r.section_no])].filter(Boolean).join(" · ") }}</a><p v-if="r.quote" class="mut">“{{ r.quote }}”</p></td>
					<td><div v-if="r.can_edit && !readOnly" class="acts">
						<button v-if="r.can_accept" type="button" class="b s p" :disabled="busy" @click="asking = r">{{ __("Chấp nhận") }}</button>
						<button v-if="r.not_in_catalog || !r.resource" type="button" class="b s" :disabled="busy" @click="link = { row: r, doctype: r.resource_doctype || 'NC Item', name: '' }">{{ __("Chọn trong danh mục") }}</button>
						<button type="button" class="b s" :disabled="busy" @click="act('reject_cls_norm_suggestion', r, __('Đã bỏ gợi ý'))">{{ __("Bỏ") }}</button></div></td>
				</tr>
				<tr v-if="!d.rows.length"><td colspan="5" class="mut">{{ __("Không có gợi ý nào.") }}</td></tr>
			</tbody>
		</table></div>
		<div v-if="d.can_edit && d.ai_enabled && !readOnly" class="bs"><button type="button" class="b" :disabled="busy" @click="start">{{ busy ? __("Đang xử lý…") : __("Gợi ý bằng AI") }}</button></div>
		<NcConfirm v-if="asking" :title="__('Chấp nhận gợi ý')" :ok-label="__('Chấp nhận')" :identity="{ name: asking.resource_label || asking.resource_text, code: asking.resource }" :consequence="__('Ghi {0} = {1} {2} vào {3}.', [asking.suggestion_type, q4(asking.value), asking.uom || '', target(asking)])" :busy="busy" :error="note" @close="asking = null" @ok="acceptOne" />
		<NcConfirm v-if="link" :title="__('Chọn trong danh mục')" :ok-label="__('Liên kết')" :identity="{ name: link.row.resource_text, code: link.row.name }" :valid="!!link.name" :busy="busy" :error="note" @close="link = null" @ok="doLink">
			<label>{{ __("Loại") }}<select v-model="link.doctype" @change="link.name = ''"><option value="NC Item">{{ __("Mặt hàng") }}</option><option value="NC Equipment">{{ __("Thiết bị") }}</option></select></label>
			<NcPicker :key="link.doctype" v-model="link.name" :doctype="link.doctype" :title-field="link.doctype === 'NC Item' ? 'item_name' : 'equipment_name'" :label="__('Bản ghi')" required />
		</NcConfirm>
	</section>
</template>

<script>
import { onMounted, ref, watch } from "vue";
import NcConfirm from "../../components/NcConfirm.vue";
import NcName from "../../components/NcName.vue";
import NcPicker from "../../components/NcPicker.vue";
import { call } from "../../api.js";
import { useJob, useWork, toast } from "../../load.js";
import { recordOf } from "../../routes.js";
import { q4 } from "./clinical.js";
import { __ } from "../../i18n.js";

// Gợi ý định mức cận lâm sàng của một hệ thống xét nghiệm (FEAT-038): cls_norm_ai.*; dùng ở hệ thống, kế hoạch và bộ định mức.
export default {
	name: "ClsNormAi",
	components: { NcConfirm, NcName, NcPicker },
	props: { name: { type: String, required: true }, readOnly: Boolean },
	emits: ["changed"],
	setup(props, { emit }) {
		const d = ref(null);
		const status = ref("Đề xuất");
		const link = ref(null);
		const { busy, note, work } = useWork();
		const wait = useJob();
		const api = (m, args) => call("normcore.api.cls_norm_ai." + m, args);
		const load = async () => (d.value = await api("list_cls_norm_suggestions", { test_system: props.name, status: status.value }));
		onMounted(() => load().catch(() => {}));
		watch(status, () => work(load));
		const asking = ref(null);
		const act = (m, r, done) => work(async () => (await api(m, { name: r.name }), await load(), m.startsWith("accept") && emit("changed")), done);
		return {
			d, status, link, asking, busy, note, q4, recordOf, act, __,
			target: (r) => (r.suggestion_type === "Lượng hóa chất mỗi test" ? __("bộ định mức Nháp") : r.suggestion_type === "Hạn dùng sau mở" ? __("danh mục mặt hàng") : __("kế hoạch chất lượng")),
			acceptOne: async () => (await act("accept_cls_norm_suggestion", asking.value, __("Đã chấp nhận gợi ý"))) && (asking.value = null),
			doLink: async () => {
				const x = link.value;
				if (await work(async () => (await api("link_cls_norm_suggestion", { name: x.row.name, resource_doctype: x.doctype, resource: x.name }), await load()), __("Đã liên kết"))) link.value = null;
			},
			start: () =>
				work(async () => {
					const r = await api("start_cls_norm_suggestion", { test_system: props.name });
					if (!r.job_id) return void toast(r.message);
					const st = await wait(() => api("get_cls_norm_suggestion_status", { job_id: r.job_id }));
					if (!st) return;
					if (st.status !== "done") throw new Error(st.message || __("AI chưa gợi ý được. Thử lại sau."));
					await load();
					toast(__("AI gợi ý {0} dòng ({1} chưa có căn cứ, {2} chưa có trong danh mục)", [st.created || 0, st.unsupported || 0, st.not_in_catalog || 0]));
				}),
		};
	},
};
</script>
