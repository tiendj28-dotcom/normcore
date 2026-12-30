<template>
	<NcScreen :title="__('Tìm trong nội dung văn bản')" :sub="__('Tìm theo từ khóa, số hiệu văn bản hoặc mã dịch vụ.')" :read-only="readOnly">
		<section class="card" style="flex:1 1 640px">
			<form class="tbar" @submit.prevent="go(0)">
				<label>{{ __("Từ khóa") }}<input v-model="f.query" type="search" /></label>
				<label>{{ __("Tìm theo") }}<select v-model="f.mode"><option value="auto">{{ __("Tự nhận") }}</option><option value="text">{{ __("Nội dung") }}</option><option value="doc_number">{{ __("Số hiệu") }}</option><option value="service">{{ __("Mã dịch vụ") }}</option></select></label>
				<label>{{ __("Hiệu lực") }}<select v-model="f.validity_status"><option value="">{{ __("Tất cả") }}</option><option v-for="s in VALIDITY" :key="s" :value="s">{{ s }}</option></select></label>
				<button type="submit" class="b p" :disabled="busy || f.query.trim().length < 2">{{ __("Tìm") }}</button>
			</form>
			<p v-if="note" class="note e" role="alert">{{ note }}</p>
			<template v-if="r">
				<p class="mut">{{ __("{0} mục khớp.", [r.total]) }}</p>
				<div v-for="x in r.rows" :key="x.name" class="sp">
					<p><a :href="'#vb.tv/muc:' + encodeURIComponent(x.name)"><b>{{ x.doc_number }} · {{ x.section_no }}</b> {{ x.heading }}</a> <span class="tag" :class="x.validity_status === 'Còn hiệu lực' ? 'p' : 'w'">{{ x.validity_status }}</span></p>
					<p class="mut">{{ plain(x.snippet) }}</p>
				</div>
				<NcPager :start="start" :size="20" :total="r.total" @go="go" />
			</template>
		</section>
	</NcScreen>
</template>

<script>
import { reactive, ref } from "vue";
import NcScreen from "../../components/NcScreen.vue";
import NcPager from "../../components/NcPager.vue";
import { call } from "../../api.js";
import { useWork } from "../../load.js";
import { __ } from "../../i18n.js";

// vb.tv/tim: tìm mục trong thư viện (FR-LIB-010): library.search_sections.
export default {
	name: "LegalSearch",
	components: { NcScreen, NcPager },
	props: { readOnly: Boolean },
	setup() {
		const f = reactive({ query: "", mode: "auto", validity_status: "" });
		const r = ref(null);
		const start = ref(0);
		const { busy, note, work } = useWork();
		return {
			f, r, start, busy, note, __, VALIDITY: ["Chưa hiệu lực", "Còn hiệu lực", "Hết hiệu lực"],
			plain: (s) => new DOMParser().parseFromString(s || "", "text/html").body.textContent,
			go: (n) => work(async () => ((r.value = await call("normcore.api.library.search_sections", { ...f, query: f.query.trim(), validity_status: f.validity_status || null, start: n, page_length: 20 })), (start.value = n))),
		};
	},
};
</script>
