<template>
	<NcScreen :title="__('Tìm trong nội dung văn bản')" :sub="__('Tìm theo từ khóa, số hiệu văn bản hoặc mã dịch vụ.')" :read-only="readOnly">
		<section class="card" style="flex:1 1 640px">
			<form class="tbar" @submit.prevent="go(0)">
				<label>{{ __("Từ khóa") }}<input ref="box" v-model="f.query" type="search" :title="__('Phím tắt Ctrl+Shift+F')" /></label>
				<label>{{ __("Tìm theo") }}<select v-model="f.mode"><option v-for="m in MODES" :key="m[0]" :value="m[0]">{{ __(m[1]) }}</option></select></label>
				<label>{{ __("Loại văn bản") }}<select v-model="f.doc_type"><option value="">{{ __("Tất cả") }}</option><option v-for="t in TYPES" :key="t" :value="t">{{ t }}</option></select></label>
				<label>{{ __("Hiệu lực") }}<select v-model="f.validity_status"><option value="">{{ __("Tất cả") }}</option><option v-for="s in VALIDITY" :key="s" :value="s">{{ s }}</option></select></label>
				<button type="submit" class="b p" :disabled="busy || f.query.trim().length < 2">{{ __("Tìm") }}</button>
			</form>
			<p v-if="note" class="note e" role="alert">{{ note }}</p>
			<template v-if="r">
				<p class="mut" role="status">{{ __("{0} mục khớp, tìm theo {1}.", [r.total, modeLabel]) }}</p>
				<p v-if="!r.total" class="mut">{{ __("Thử từ ngắn hơn, bỏ bớt bộ lọc, hoặc kiểm tra văn bản đã lập chỉ mục chưa.") }}</p>
				<div v-for="x in r.rows" :key="x.section" class="sp" style="padding:12px 14px;margin-bottom:8px">
					<p><a :href="'#vb.tv/muc:' + encodeURIComponent(x.section)"><b>{{ x.doc_number }} · {{ x.section_no }}</b> {{ x.heading }}</a> <span class="tag" :class="x.validity_status === 'Còn hiệu lực' ? 'p' : 'w'">{{ x.validity_status || "—" }}</span> <span class="tag t">{{ __("Khớp: {0}", [x.match]) }}</span></p>
					<p class="mut">{{ x.doc_title }}<template v-if="x.page_from"> · {{ x.page_to && x.page_to !== x.page_from ? __("trang {0}–{1}", [x.page_from, x.page_to]) : __("trang {0}", [x.page_from]) }}</template></p>
					<p><template v-for="(p, i) in cut(x.snippet)" :key="i"><mark v-if="i % 2">{{ p }}</mark><template v-else>{{ p }}</template></template></p>
				</div>
				<NcPager :start="start" :size="20" :total="r.total" @go="go" />
			</template>
		</section>
	</NcScreen>
</template>

<script>
import { computed, onBeforeUnmount, onMounted, reactive, ref } from "vue";
import NcScreen from "../../components/NcScreen.vue";
import NcPager from "../../components/NcPager.vue";
import { call } from "../../api.js";
import { useWork } from "../../load.js";
import { __ } from "../../i18n.js";

const MODES = [["auto", "Tự nhận"], ["text", "Nội dung"], ["doc_number", "Số hiệu"], ["service", "Mã dịch vụ"]];
const TYPES = ["Luật", "Nghị định", "Thông tư", "Quyết định", "Công văn", "Tài liệu nội bộ", "Tài liệu của hãng"];
// vb.tv/tim: tìm mục trong thư viện (FR-LIB-010): library.search_sections.
export default {
	name: "LegalSearch",
	components: { NcScreen, NcPager },
	props: { readOnly: Boolean },
	setup() {
		const f = reactive({ query: "", mode: "auto", doc_type: "", validity_status: "" });
		const r = ref(null);
		const start = ref(0);
		const box = ref(null);
		const asked = ref(""); // từ khóa của kết quả đang hiện, để tô đậm đúng chữ đã tìm
		const { busy, note, work } = useWork();
		const onKey = (e) => {
			if (!(e.ctrlKey || e.metaKey) || !e.shiftKey || e.key.toLowerCase() !== "f" || !box.value) return;
			e.preventDefault();
			box.value.focus();
			box.value.select();
		};
		onMounted(() => window.addEventListener("keydown", onKey));
		onBeforeUnmount(() => window.removeEventListener("keydown", onKey));
		return {
			f, r, start, box, busy, note, __, MODES, TYPES, VALIDITY: ["Chưa hiệu lực", "Còn hiệu lực", "Hết hiệu lực"],
			modeLabel: computed(() => __((MODES.find((m) => m[0] === r.value.mode) || MODES[0])[1]).toLowerCase()),
			// Phần tử lẻ của kết quả là chữ khớp từ khóa.
			cut: (s) => String(s || "").split(new RegExp("(" + asked.value.replace(/[.*+?^${}()|[\]\\]/g, "\\$&").replace(/\s+/g, "\\s+") + ")", "i")),
			go: (n) =>
				work(async () => {
					const query = f.query.trim();
					const got = await call("normcore.api.library.search_sections", { query, mode: f.mode, doc_type: f.doc_type || null, validity_status: f.validity_status || null, start: n, page_length: 20 });
					asked.value = query;
					r.value = got;
					start.value = n;
				}),
		};
	},
};
</script>
