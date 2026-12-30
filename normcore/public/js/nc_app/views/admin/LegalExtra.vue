<template>
	<section class="card" style="flex:1 1 640px">
		<h2>{{ __("Chỉ mục và thay thế") }}</h2>
		<p>{{ __("Chỉ mục") }}: <span class="tag" :class="status === 'Đã lập' ? 'p' : status === 'Lỗi' ? 'e' : 'w'">{{ status || "—" }}</span>
			<template v-if="list"> · {{ __("{0} mục", [list.total]) }}</template></p>
		<p v-if="waiting" class="mut" role="status">{{ tries < MAX_TRIES ? __("Đang lập chỉ mục, tự cập nhật mỗi 10 giây.") : __("Lập chỉ mục lâu hơn bình thường. Bấm Cập nhật trạng thái để xem lại.") }}</p>
		<p v-if="note && !dialog" class="note e pre" role="alert">{{ note }}</p>
		<div class="bs">
			<button v-if="!readOnly" type="button" class="b" :disabled="busy || status === 'Đang lập'" @click="open('index')">{{ __("Lập lại chỉ mục") }}</button>
			<button type="button" class="b" :disabled="busy" @click="load">{{ __("Cập nhật trạng thái") }}</button>
			<button v-if="!readOnly" type="button" class="b" :disabled="busy" @click="open('replace')">{{ __("Khai báo thay thế văn bản cũ") }}</button>
			<a v-if="+doc.is_procedure_guideline && canOpen('vb.ax')" class="b" :href="'#vb.ax/' + encodeURIComponent(name)">{{ __("Ánh xạ mục với dịch vụ") }}</a>
		</div>
		<template v-if="replacedBy.length">
			<h3>{{ __("Bị thay thế bởi") }}</h3>
			<ul><li v-for="r in replacedBy" :key="r.document"><a :href="'#vb.tv/' + encodeURIComponent(r.document)">{{ r.doc_number }}</a> {{ r.title }} · {{ r.scope }}{{ r.sections ? ": " + r.sections : "" }} · {{ __("từ {0}", [ngay(r.from_date)]) }}</li></ul>
		</template>
		<template v-if="list && list.total">
			<h3>{{ __("Các mục đã tách") }}</h3>
			<div class="tw"><table class="t">
				<thead><tr><th>{{ __("Số mục") }}</th><th>{{ __("Tiêu đề") }}</th><th>{{ __("Trang") }}</th><th>{{ __("Hiệu lực") }}</th></tr></thead>
				<tbody><tr v-for="s in list.rows" :key="s.name"><td>{{ s.section_no }}</td><td><a :href="sectionHref(s.name)">{{ s.heading || __("(không có tiêu đề)") }}</a></td><td>{{ pages(s) }}</td><td><span class="tag" :class="s.validity_status === 'Còn hiệu lực' ? 'p' : 'w'">{{ s.validity_status || "—" }}</span></td></tr></tbody>
			</table></div>
			<NcPager :start="start" :size="SIZE" :total="list.total" @go="go" />
		</template>
		<NcConfirm v-if="dialog === 'index'" :title="__('Lập lại chỉ mục')" :ok-label="__('Lập lại chỉ mục')" :identity="{ name: doc.title, code: doc.doc_number }" :consequence="__('Đọc lại tệp gốc và tách mục lại từ đầu. Chữ đã sửa tay ở các mục bị ghi đè; bản cũ còn trong lịch sử sửa của từng mục.')" :busy="busy" :error="note" @close="dialog = ''" @ok="reindex" />
		<NcConfirm v-if="dialog === 'replace'" :title="__('Khai báo thay thế văn bản cũ')" :ok-label="__('Khai báo')" :identity="{ name: doc.title, code: doc.doc_number }" :consequence="consequence" :warnings="[__('Quy trình đã ban hành có trích dẫn phần bị thay thế sẽ được đánh dấu Cần rà soát.')]" :valid="valid" :busy="busy" :error="note" @close="dialog = ''" @ok="replace">
			<NcPicker v-model="f.old" doctype="NC Legal Document" title-field="doc_number" :search-fields="['title']" :filters="{ name: ['!=', name] }" :label="__('Văn bản bị thay thế')" required />
			<label>{{ __("Phạm vi") }} *<select v-model="f.scope"><option value="Toàn bộ">{{ __("Toàn bộ") }}</option><option value="Một phần">{{ __("Một phần") }}</option></select></label>
			<label>{{ __("Từ ngày") }} *<input v-model="f.from" type="date" /></label>
			<fieldset v-if="f.scope === 'Một phần' && f.old"><legend>{{ __("Các mục bị thay thế") }} *</legend>
				<p v-if="!oldSections.length" class="mut">{{ __("Văn bản này chưa tách mục. Lập chỉ mục cho nó trước, hoặc chọn phạm vi Toàn bộ.") }}</p>
				<div style="max-height:220px;overflow:auto"><label v-for="s in oldSections" :key="s.name" style="display:block"><input v-model="f.sections" type="checkbox" :value="s.section_no" /> {{ s.section_no }} {{ s.heading || "" }}</label></div>
			</fieldset>
		</NcConfirm>
	</section>
</template>

<script>
import { computed, onBeforeUnmount, onMounted, reactive, ref, watch } from "vue";
import NcConfirm from "../../components/NcConfirm.vue";
import NcPager from "../../components/NcPager.vue";
import NcPicker from "../../components/NcPicker.vue";
import { call, getList } from "../../api.js";
import { useWork } from "../../load.js";
import { sectionHref } from "../../approval.js";
import { ngay } from "../../format.js";
import { canOpen } from "../../routes.js";
import { __ } from "../../i18n.js";

const SIZE = 50;
const MAX_TRIES = 30;
// Dưới form văn bản (FR-LIB-003, 006, 007; UC-002): chỉ mục, các mục đã tách, khai báo và tra ngược thay thế.
export default {
	name: "LegalExtra",
	components: { NcConfirm, NcPager, NcPicker },
	props: { name: { type: String, required: true }, doc: { type: Object, required: true }, readOnly: Boolean },
	emits: ["changed"],
	setup(props, { emit }) {
		const api = (m, args) => call("normcore.api.library." + m, args);
		const status = ref(props.doc.index_status);
		const list = ref(null);
		const start = ref(0);
		const replacedBy = ref([]);
		const dialog = ref("");
		const tries = ref(0);
		const oldSections = ref([]);
		const f = reactive({ old: "", scope: "Toàn bộ", from: "", sections: [] });
		const { busy, note, work } = useWork();
		const waiting = computed(() => ["Chưa lập", "Đang lập"].includes(status.value) && !!props.doc.file);
		let timer = 0;
		let alive = true;
		async function fetchAll() {
			const [row, sec, sup] = await Promise.all([
				getList("NC Legal Document", { name: props.name }, ["index_status", "index_error"]),
				api("get_sections", { legal_document: props.name, start: start.value, page_length: SIZE }),
				api("get_supersessions", { legal_document: props.name }),
			]);
			status.value = row[0].index_status;
			list.value = sec;
			replacedBy.value = sup.superseded_by || [];
			if (status.value === "Lỗi") note.value = row[0].index_error || "";
			plan();
		}
		function plan() {
			clearTimeout(timer);
			if (!alive || !waiting.value || tries.value >= MAX_TRIES) return;
			timer = setTimeout(() => (tries.value++, fetchAll().catch(() => plan())), 10000);
		}
		const load = () => ((tries.value = 0), work(fetchAll));
		onMounted(load);
		onBeforeUnmount(() => ((alive = false), clearTimeout(timer)));
		watch(() => [f.old, f.scope], async ([old, scope]) => {
			f.sections = [];
			oldSections.value = [];
			if (!old || scope !== "Một phần") return;
			const got = await api("get_sections", { legal_document: old, page_length: 500 }).catch(() => ({ rows: [] }));
			if (f.old === old) oldSections.value = got.rows;
		});
		const dayBefore = (d) => {
			const [y, m, n] = d.split("-").map(Number);
			return new Date(Date.UTC(y, m - 1, n - 1)).toISOString().slice(0, 10);
		};
		return {
			canOpen,
			status, list, start, replacedBy, dialog, tries, waiting, oldSections, f, busy, note, load, ngay, sectionHref, SIZE, MAX_TRIES, __,
			go: (n) => ((start.value = n), load()),
			pages: (s) => (!s.page_from ? "—" : !s.page_to || s.page_to === s.page_from ? String(s.page_from) : s.page_from + "–" + s.page_to),
			open: (what) => {
				note.value = "";
				if (what === "replace") Object.assign(f, { old: "", scope: "Toàn bộ", from: String(props.doc.effective_date || "").slice(0, 10), sections: [] });
				dialog.value = what;
			},
			valid: computed(() => !!f.old && !!f.from && (f.scope === "Toàn bộ" || f.sections.length > 0)),
			consequence: computed(() => (f.from ? (f.scope === "Toàn bộ" ? __("Văn bản cũ hết hiệu lực sau ngày {0}.", [ngay(dayBefore(f.from))]) : __("Các mục được chọn hết hiệu lực sau ngày {0}; phần còn lại vẫn dùng.", [ngay(dayBefore(f.from))])) : __("Chọn ngày bắt đầu thay thế."))),
			replace: async () => {
				const ok = await work(() => api("declare_supersession", { legal_document: props.name, superseded_document: f.old, scope: f.scope, from_date: f.from, sections: f.scope === "Một phần" ? f.sections : [] }), __("Đã khai báo thay thế"));
				if (!ok) return;
				dialog.value = "";
				emit("changed");
				load();
			},
			reindex: async () => {
				const r = await work(() => api("reindex", { legal_document: props.name }), __("Đã xếp việc lập chỉ mục: {0}", [props.name]));
				if (!r) return;
				status.value = r.index_status;
				dialog.value = "";
				tries.value = 0;
				plan();
			},
		};
	},
};
</script>
