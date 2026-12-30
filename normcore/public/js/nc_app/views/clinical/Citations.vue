<template>
	<div>
		<h2>{{ __("Trích dẫn văn bản") }} <small class="mut">({{ rows.length }})</small></h2>
		<p v-if="note" class="note e pre" role="alert">{{ note }}</p>
		<div class="tw"><table class="t">
			<thead><tr><th>{{ __("Dùng cho") }}</th><th>{{ __("Văn bản và mục") }}</th><th>{{ __("Quan hệ") }}</th><th>{{ __("Trích nguyên văn, lý do") }}</th><th v-if="canEdit"></th></tr></thead>
			<tbody>
				<template v-for="c in rows" :key="c.name">
					<tr>
						<td>{{ c.target_step_id ? __("Bước {0}", [c.target_step_id]) : titleOf(c.target_section) }}</td>
						<td>{{ c.section_label || c.legal_document || "—" }}
							<div v-if="c.legal_section" class="acts"><button type="button" class="b s" :disabled="busy" @click="look(c)">{{ __("Xem nguồn") }}</button></div>
							<p v-if="src && src.row === c.name"><a v-if="src.file_url" :href="src.file_url + (src.file_kind === 'pdf' && src.page_from ? '#page=' + src.page_from : '')" target="_blank" rel="noopener">{{ src.page_from ? __("Mở tệp ở trang {0}", [src.page_from]) : __("Mở tệp gốc") }}</a><span v-else class="mut">{{ __("Văn bản chưa có tệp gốc.") }}</span> · <a :href="sectionHref(c.legal_section)">{{ __("Mở mục {0}", [src.section_no]) }}</a></p></td>
						<td><span class="tag" :class="c.relation === 'Theo hướng dẫn' ? 'p' : 'w'">{{ c.relation }}</span></td>
						<td><span class="pre">{{ c.quote || "—" }}</span><p v-if="c.deviation_reason" class="mut">{{ __("Lý do khác biệt") }}: {{ c.deviation_reason }}</p></td>
						<td v-if="canEdit"><div class="acts"><button type="button" class="b s" :disabled="busy" @click="edit(c)">{{ __("Sửa") }}</button><button type="button" class="b s" :disabled="busy" @click="deleting = c">{{ __("Xóa") }}</button></div></td>
					</tr>
				</template>
				<tr v-if="!rows.length"><td colspan="5" class="mut">{{ __("Chưa có trích dẫn nào.") }}</td></tr>
			</tbody>
		</table></div>
		<button v-if="canEdit && !f" type="button" class="b s" @click="edit(null)">{{ __("Thêm trích dẫn") }}</button>
		<form v-if="f" class="form-grid card" @submit.prevent="save">
			<label>{{ __("Dùng cho") }} *<select v-model="f.target"><option value="">—</option>
				<option v-for="s in sections" :key="s.key" :value="'s:' + s.label">{{ s.title }}</option>
				<option v-for="s in steps" :key="s.step_id" :value="'b:' + s.step_id">{{ __("Bước {0}", [s.step_id]) }} · {{ s.step_title }}</option></select></label>
			<label>{{ __("Quan hệ") }} *<select v-model="f.relation"><option v-for="r in RELATIONS" :key="r" :value="r">{{ r }}</option></select></label>
			<NcPicker v-model="f.legal_document" :fetcher="findDoc" :title="docTitle" :label="__('Văn bản')" @picked="docTitle = $event.title" />
			<label>{{ __("Mục của văn bản") }}<select v-model="f.legal_section" :disabled="!f.legal_document"><option value="">—</option><option v-for="s in parts" :key="s.name" :value="s.name">{{ s.section_no }} {{ s.heading || "" }}</option></select></label>
			<label class="full">{{ __("Trích nguyên văn") }}<textarea v-model="f.quote" rows="3"></textarea></label>
			<label v-if="f.relation === 'Khác biệt'" class="full">{{ __("Lý do khác biệt") }} *<textarea v-model="f.deviation_reason" rows="2"></textarea></label>
			<div class="bs"><button type="button" class="b" @click="f = null">{{ __("Hủy") }}</button><button type="submit" class="b p" :disabled="busy || !f.target || (f.relation === 'Khác biệt' && !f.deviation_reason.trim())">{{ __("Lưu trích dẫn") }}</button></div>
		</form>
		<NcConfirm v-if="deleting" :title="__('Xóa trích dẫn')" :ok-label="__('Xóa')" :identity="{ name: deleting.section_label || deleting.relation, code: deleting.target_step_id || deleting.target_section }" :consequence="__('Trích dẫn bị xóa khỏi bản nháp.')" :busy="busy" :error="note" @close="deleting = null" @ok="remove" />
	</div>
</template>

<script>
import { ref, watch } from "vue";
import NcConfirm from "../../components/NcConfirm.vue";
import NcPicker from "../../components/NcPicker.vue";
import { call } from "../../api.js";
import { useWork } from "../../load.js";
import { sectionHref } from "../../approval.js";
import { __ } from "../../i18n.js";

const RELATIONS = ["Theo hướng dẫn", "Khác biệt", "Chưa có căn cứ"];
// Trích dẫn văn bản cho phần hoặc bước (FR-PROC-007): procedure.add_citation, update_citation, delete_citation.
export default {
	name: "Citations",
	components: { NcConfirm, NcPicker },
	props: { procedure: { type: String, required: true }, rows: { type: Array, required: true }, steps: { type: Array, required: true }, sections: { type: Array, required: true }, canEdit: Boolean },
	emits: ["changed"],
	setup(props, { emit }) {
		const f = ref(null);
		const deleting = ref(null);
		const docs = ref(null);
		const docTitle = ref("");
		const src = ref(null);
		const parts = ref([]);
		const { busy, note, work } = useWork();
		const api = (m, args) => call("normcore.api.procedure." + m, args);
		const allDocs = async () => (docs.value = docs.value || (await api("list_legal_documents")));
		watch(() => f.value && f.value.legal_document, async (v, old) => {
			parts.value = [];
			if (!v) return;
			if (old) f.value.legal_section = "";
			parts.value = await api("list_legal_sections", { legal_document: v }).catch(() => []);
		});
		return {
			f, deleting, docTitle, parts, busy, note, src, sectionHref, RELATIONS, __,
			// Khóa của trích dẫn là nhãn chuẩn; mẫu xét nghiệm hiện tên phần khác nhãn.
			titleOf: (label) => (props.sections.find((s) => s.label === label) || {}).title || label || "—",
			look: (c) => work(async () => (src.value = { row: c.name, ...(await call("normcore.api.library.get_source_view", { section: c.legal_section })) })),
			findDoc: async (txt) => {
				const t = txt.toLowerCase();
				return (await allDocs()).filter((d) => (d.doc_number + " " + d.title).toLowerCase().includes(t)).slice(0, 20).map((d) => ({ name: d.name, title: d.doc_number + " · " + d.title }));
			},
			edit: async (c) => {
				note.value = docTitle.value = "";
				if (c && c.legal_document) {
					const d = (await allDocs().catch(() => [])).find((x) => x.name === c.legal_document);
					docTitle.value = d ? d.doc_number + " · " + d.title : "";
				}
				f.value = c
					? { name: c.name, target: c.target_step_id ? "b:" + c.target_step_id : c.target_section ? "s:" + c.target_section : "", relation: c.relation, legal_document: c.legal_document || "", legal_section: c.legal_section || "", quote: c.quote || "", deviation_reason: c.deviation_reason || "" }
					: { name: "", target: "", relation: "Theo hướng dẫn", legal_document: "", legal_section: "", quote: "", deviation_reason: "" };
			},
			save: async () => {
				const x = f.value;
				const [kind, value] = [x.target.slice(0, 1), x.target.slice(2)];
				const args = { procedure: props.procedure, target_section: kind === "s" ? value : "", target_step_id: kind === "b" ? value : "", relation: x.relation, legal_document: x.legal_document, legal_section: x.legal_section, quote: x.quote.trim(), deviation_reason: x.relation === "Khác biệt" ? x.deviation_reason.trim() : "" };
				if (!(await work(() => (x.name ? api("update_citation", { ...args, citation: x.name }) : api("add_citation", args)), __("Đã lưu trích dẫn")))) return;
				f.value = null;
				emit("changed");
			},
			remove: async () => {
				if (!(await work(() => api("delete_citation", { procedure: props.procedure, citation: deleting.value.name }), __("Đã xóa trích dẫn")))) return;
				deleting.value = null;
				emit("changed");
			},
		};
	},
};
</script>
