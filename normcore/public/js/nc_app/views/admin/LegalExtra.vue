<template>
	<section class="card" style="flex:1 1 640px">
		<h2>{{ __("Chỉ mục và thay thế") }}</h2>
		<p>{{ __("Chỉ mục") }}: <span class="tag" :class="status === 'Đã lập' ? 'p' : status === 'Lỗi' ? 'e' : 'w'">{{ status || "—" }}</span>
			<template v-if="sections !== null"> · {{ __("{0} mục", [sections]) }}</template></p>
		<p v-if="note" class="note e" role="alert">{{ note }}</p>
		<div class="bs">
			<button v-if="!readOnly" type="button" class="b" :disabled="busy || status === 'Đang lập'" @click="reindex">{{ __("Lập lại chỉ mục") }}</button>
			<button type="button" class="b" :disabled="busy" @click="load">{{ __("Cập nhật trạng thái") }}</button>
			<a v-if="+doc.is_procedure_guideline" class="b" :href="'#vb.ax/' + encodeURIComponent(name)">{{ __("Ánh xạ mục với dịch vụ") }}</a>
		</div>
		<template v-if="replacedBy.length">
			<h3>{{ __("Bị thay thế bởi") }}</h3>
			<ul><li v-for="r in replacedBy" :key="r.document"><a :href="'#vb.tv/' + encodeURIComponent(r.document)">{{ r.doc_number }}</a> {{ r.title }} · {{ r.scope }} · {{ __("từ {0}", [ngay(r.from_date)]) }}</li></ul>
		</template>
	</section>
</template>

<script>
import { onMounted, ref } from "vue";
import { call, getList } from "../../api.js";
import { toast } from "../../load.js";
import { ngay } from "../../format.js";
import { __ } from "../../i18n.js";

// Dưới form văn bản: trạng thái chỉ mục, lập lại, văn bản thay thế nó (FR-LIB-003, 007; NORM-115 T14).
export default {
	name: "LegalExtra",
	props: { name: { type: String, required: true }, doc: { type: Object, required: true }, readOnly: Boolean },
	setup(props) {
		const status = ref(props.doc.index_status);
		const sections = ref(null);
		const replacedBy = ref([]);
		const note = ref("");
		const busy = ref(false);
		async function run(fn) {
			busy.value = true;
			note.value = "";
			try {
				await fn();
			} catch (e) {
				note.value = e.message;
			} finally {
				busy.value = false;
			}
		}
		const load = () =>
			run(async () => {
				const [row, sec, sup] = await Promise.all([
					getList("NC Legal Document", { name: props.name }, ["index_status", "index_error"]),
					call("normcore.api.library.get_sections", { legal_document: props.name, page_length: 1 }),
					call("normcore.api.library.get_supersessions", { legal_document: props.name }),
				]);
				status.value = row[0].index_status;
				if (status.value === "Lỗi") note.value = row[0].index_error || "";
				sections.value = sec.total;
				replacedBy.value = sup.superseded_by || [];
			});
		onMounted(load);
		return {
			status, sections, replacedBy, note, busy, load, ngay, __,
			reindex: () =>
				run(async () => {
					status.value = (await call("normcore.api.library.reindex", { legal_document: props.name })).index_status;
					toast(__("Đã xếp việc lập chỉ mục: {0}", [props.name]));
				}),
		};
	},
};
</script>
