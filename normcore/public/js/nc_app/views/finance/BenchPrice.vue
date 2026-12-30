<template>
	<section class="card" style="flex:1 1 640px">
		<h2>{{ __("Xác nhận và giá hiệu chỉnh") }}</h2>
		<p><span class="tag" :class="doc.status === 'Đã xác nhận' ? 'p' : doc.status === 'Loại bỏ' ? '' : 'w'">{{ doc.status }}</span>
			<template v-if="adj"> · {{ adj.adjusted_price == null ? __("Chưa tính được giá hiệu chỉnh: thiếu chỉ số giá.") : __("Giá quy về tháng {0}: {1}", [thang(adj.target_month), dg(adj.adjusted_price)]) }}</template></p>
		<p v-if="adj && adj.adjusted_price != null" class="mut">{{ __("Chỉ số giá tháng hiệu lực {0}, tháng quy đổi {1}.", [n2(adj.index_effective), n2(adj.index_target)]) }}</p>
		<p v-if="note" class="note e pre" role="alert">{{ note }}</p>
		<div v-if="!readOnly" class="bs">
			<button v-if="doc.status === 'Đề xuất'" type="button" class="b p" :disabled="busy || !doc.technical_service" @click="act('confirm_prices', __('Đã xác nhận {0}', [name]))">{{ __("Xác nhận") }}</button>
			<button v-if="doc.status !== 'Loại bỏ'" type="button" class="b" :disabled="busy" @click="act('reject_prices', __('Đã loại bỏ {0}', [name]))">{{ __("Loại bỏ") }}</button>
			<button v-if="doc.status !== 'Đề xuất'" type="button" class="b" :disabled="busy" @click="act('reopen_prices', __('Đã mở lại {0}', [name]))">{{ __("Mở lại") }}</button>
			<span v-if="doc.status === 'Đề xuất' && !doc.technical_service" class="mut">{{ __("Chọn dịch vụ của viện ở trên và lưu rồi mới xác nhận được.") }}</span>
		</div>
		<p v-if="web"><a :href="web" target="_blank" rel="noopener noreferrer">{{ __("Mở trang nguồn") }}</a></p>
	</section>
</template>

<script>
import { computed, onMounted, ref } from "vue";
import { call } from "../../api.js";
import { useWork, toast } from "../../load.js";
import { dg, n2, ngay } from "../../format.js";
import { __ } from "../../i18n.js";

// Dưới form giá tham chiếu (SCR-DSK-025, BR-ADJ-009): benchmark.confirm/reject/reopen_prices, get_adjusted_price.
export default {
	name: "BenchPrice",
	props: { name: { type: String, required: true }, doc: { type: Object, required: true }, readOnly: Boolean },
	emits: ["changed"],
	setup(props, { emit }) {
		const adj = ref(null);
		const { busy, note, work } = useWork();
		const load = async () => (adj.value = await call("normcore.api.benchmark.get_adjusted_price", { name: props.name }).catch(() => null));
		onMounted(load);
		return {
			adj, busy, note, dg, n2, __,
			thang: (v) => ngay(String(v || "").length === 7 ? v + "-01" : v).slice(3),
			web: computed(() => (/^https?:\/\//i.test(props.doc.source_url || "") ? props.doc.source_url : "")),
			act: (method, done) =>
				work(async () => {
					const r = await call("normcore.api.benchmark." + method, { names: [props.name] });
					if (r.errors.length) throw new Error(r.errors[0].message);
					toast(done);
					emit("changed");
				}),
		};
	},
};
</script>
