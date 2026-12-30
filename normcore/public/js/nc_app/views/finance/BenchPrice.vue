<template>
	<section class="card" style="flex:1 1 640px">
		<h2>{{ __("Xác nhận và giá hiệu chỉnh") }}</h2>
		<p><span class="tag" :class="doc.status === 'Đã xác nhận' ? 'p' : doc.status === 'Loại bỏ' ? '' : 'w'">{{ doc.status }}</span>
			<template v-if="adj"> · {{ adj.adjusted_price == null ? (adj.missing || []).length ? __("Chưa tính được giá hiệu chỉnh: thiếu chỉ số giá tháng {0}.", [adj.missing.map(thang).join(", ")]) : __("Chưa tính được giá hiệu chỉnh: chưa có chỉ số giá nào.") : __("Giá quy về tháng {0}: {1}", [thang(adj.target_month), dg(adj.adjusted_price)]) }}</template></p>
		<p v-if="adj && adj.adjusted_price != null" class="mut">{{ __("Chỉ số giá tháng hiệu lực {0}, tháng quy đổi {1}.", [n2(adj.index_effective), n2(adj.index_target)]) }}</p>
		<p v-if="doc.ai_log" class="note w">{{ __("Dòng này do AI trích từ tệp. Đối chiếu tên dịch vụ, giá và ngày với trang gốc trước khi xác nhận.") }}</p>
		<p v-if="note" class="note e pre" role="alert">{{ note }}</p>
		<div v-if="!readOnly" class="bs">
			<button v-if="doc.status === 'Đề xuất'" type="button" class="b p" :disabled="busy || !service || dirty" @click="act('confirm_prices', __('Đã xác nhận {0}', [name]))">{{ __("Xác nhận") }}</button>
			<button v-if="doc.status !== 'Loại bỏ'" type="button" class="b" :disabled="busy" @click="act('reject_prices', __('Đã loại bỏ {0}', [name]))">{{ __("Loại bỏ") }}</button>
			<button v-if="doc.status !== 'Đề xuất'" type="button" class="b" :disabled="busy" @click="act('reopen_prices', __('Đã mở lại {0}', [name]))">{{ __("Mở lại") }}</button>
			<span v-if="doc.status === 'Đề xuất' && (!service || dirty)" class="mut">{{ dirty ? __("Có thay đổi chưa lưu ở form trên. Lưu rồi mới xác nhận được.") : __("Chọn dịch vụ của viện ở trên rồi mới xác nhận được.") }}</span>
		</div>
		<p class="acts"><a v-if="web" :href="web" target="_blank" rel="noopener noreferrer">{{ __("Mở trang nguồn") }}</a><a v-if="doc.source_file" :href="doc.source_file" target="_blank" rel="noopener">{{ __("Mở tệp nguồn") }}</a></p>
	</section>
</template>

<script>
import { computed, ref, watch } from "vue";
import { call } from "../../api.js";
import { useWork, toast } from "../../load.js";
import { readNumber } from "../../fields.js";
import { dg, n2, ngay } from "../../format.js";
import { __ } from "../../i18n.js";

const norm = (v) => String(v == null ? "" : v).trim();
// Dưới form giá tham chiếu (SCR-DSK-025, BR-ADJ-009): benchmark.confirm/reject/reopen_prices, get_adjusted_price.
export default {
	name: "BenchPrice",
	props: { name: { type: String, required: true }, doc: { type: Object, required: true }, live: { type: Object, default: null }, version: { type: String, default: "" }, readOnly: Boolean },
	emits: ["changed"],
	setup(props, { emit }) {
		const adj = ref(null);
		const { busy, note, work } = useWork();
		const load = async () => (adj.value = await call("normcore.api.benchmark.get_adjusted_price", { name: props.name }).catch(() => null));
		watch(() => [props.name, props.version], load, { immediate: true });
		const now = computed(() => props.live || props.doc);
		const service = computed(() => now.value.technical_service || "");
		// Dịch vụ vừa chọn đi kèm lệnh xác nhận; các ô khác đổi mà chưa lưu thì phải lưu trước.
		const dirty = computed(() => ["price_category", "facility", "effective_date", "service_name_raw", "source_doc_no", "source_url"].some((k) => k in now.value && norm(now.value[k]) !== norm(props.doc[k])) || ("price" in now.value && readNumber(now.value.price) !== Number(props.doc.price)));
		return {
			adj, busy, note, service, dirty, dg, n2, __,
			thang: (v) => ngay(String(v || "").length === 7 ? v + "-01" : v).slice(3),
			web: computed(() => (/^(https?:\/\/|\/private\/files\/|\/files\/)/i.test(props.doc.source_url || "") ? props.doc.source_url : "")),
			act: (method, done) =>
				work(async () => {
					const r = await call("normcore.api.benchmark." + method, { names: [props.name], ...(method === "confirm_prices" && service.value !== props.doc.technical_service ? { technical_service: service.value } : {}) });
					if (r.errors.length) throw new Error(r.errors[0].message);
					toast(done);
					emit("changed");
				}),
		};
	},
};
</script>
