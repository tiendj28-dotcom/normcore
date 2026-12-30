<template>
	<section class="card" style="flex:1 1 480px">
		<h2>{{ __("Trang gốc") }}</h2>
		<p v-if="v && v.file_url"><a class="b" :href="v.file_url + (v.file_kind === 'pdf' && v.page_from ? '#page=' + v.page_from : '')" target="_blank" rel="noopener">{{ v.page_from ? __("Mở tệp ở trang {0}", [v.page_from]) : __("Mở tệp") }}</a></p>
		<p v-else class="mut">{{ __("Văn bản chưa có tệp gốc.") }}</p>
		<p><a class="b s" :href="'#vb.tv/' + encodeURIComponent(doc.legal_document)">{{ __("Mở văn bản") }}</a></p>
	</section>
</template>

<script>
import { onMounted, ref } from "vue";
import { call } from "../../api.js";
import { __ } from "../../i18n.js";

// Dưới form mục văn bản (FR-LIB-006): library.get_source_view.
export default {
	name: "SectionExtra",
	props: { name: { type: String, required: true }, doc: { type: Object, required: true } },
	setup(props) {
		const v = ref(null);
		onMounted(async () => (v.value = await call("normcore.api.library.get_source_view", { section: props.name }).catch(() => null)));
		return { v, __ };
	},
};
</script>
