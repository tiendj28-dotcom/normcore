<template>
	<section class="card" style="flex:1 1 640px">
		<h2>{{ __("Đơn giá của mặt hàng") }}</h2>
		<p v-if="note" class="note e" role="alert">{{ note }}</p>
		<div class="tw"><table class="t">
			<thead><tr><th>{{ __("Mã đơn giá") }}</th><th class="num">{{ __("Đơn giá") }}</th><th>{{ __("Nguồn") }}</th><th>{{ __("Chứng từ") }}</th><th>{{ __("Hiệu lực") }}</th><th>{{ __("Xác minh") }}</th><th></th></tr></thead>
			<tbody>
				<tr v-for="r in rows" :key="r.name">
					<td>{{ r.price_code || r.name }}</td><td class="num">{{ dg(r.unit_price) }}</td><td>{{ r.price_source }}</td>
					<td>{{ r.document_no }} <a v-if="r.attachment" :href="r.attachment" target="_blank" rel="noopener">{{ __("Mở tệp") }}</a></td>
					<td>{{ ngay(r.valid_from) }} – {{ r.valid_to ? ngay(r.valid_to) : __("nay") }}</td>
					<td><span class="tag" :class="r.verification_status === 'Đã xác minh' ? 'p' : 'w'">{{ r.verification_status }}</span></td>
					<td><div class="acts"><a class="b s" :href="'#nl.mh/gia:' + encodeURIComponent(r.name)">{{ readOnly ? __("Xem") : __("Mở") }}</a>
						<button v-if="!readOnly && r.verification_status !== 'Đã xác minh'" type="button" class="b s" :disabled="busy || !r.attachment" :title="r.attachment ? '' : __('Cần đính kèm tệp chứng từ trước')" @click="verify(r)">{{ __("Xác minh") }}</button></div></td>
				</tr>
				<tr v-if="!rows.length"><td colspan="7" class="mut">{{ __("Chưa có đơn giá nào.") }}</td></tr>
			</tbody>
		</table></div>
		<a v-if="!readOnly" class="b" :href="'#nl.mh/gia:+item=' + encodeURIComponent(name)">{{ __("Thêm đơn giá") }}</a>
	</section>
</template>

<script>
import { onMounted, ref } from "vue";
import { call, getList } from "../../api.js";
import { toast } from "../../load.js";
import { dg, ngay } from "../../format.js";
import { __ } from "../../i18n.js";

// Đơn giá của một mặt hàng dưới form mặt hàng (NORM-115 T14): item.verify_price, cần tệp chứng từ (FR-RES-016).
export default {
	name: "ItemPrices",
	props: { name: { type: String, required: true }, readOnly: Boolean },
	setup(props) {
		const rows = ref([]);
		const note = ref("");
		const busy = ref(false);
		const load = async () => {
			try {
				rows.value = await getList("NC Item Price", { item: props.name }, ["name", "price_code", "unit_price", "price_source", "document_no", "attachment", "valid_from", "valid_to", "verification_status"], { order_by: "valid_from desc" });
			} catch (e) {
				note.value = e.message;
			}
		};
		onMounted(load);
		return {
			rows, note, busy, dg, ngay, __,
			verify: async (r) => {
				busy.value = true;
				note.value = "";
				try {
					await call("normcore.api.item.verify_price", { name: r.name });
					toast(__("Đã xác minh đơn giá {0}", [r.price_code || r.name]));
					await load();
				} catch (e) {
					note.value = e.message;
				} finally {
					busy.value = false;
				}
			},
		};
	},
};
</script>
