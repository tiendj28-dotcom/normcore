<template>
	<section v-if="item" class="card" style="flex:1 1 320px"><h2>{{ __("Đơn vị của số lượng xuất") }}</h2><p><b>{{ item.uom || "—" }}</b> <span class="mut">· {{ item.item_name }}</span></p></section>
</template>

<script>
import { ref } from "vue";
import { getList } from "../../api.js";
import { useLive } from "../clinical/useLive.js";
import { __ } from "../../i18n.js";

// Dưới form xuất kho thực tế (SCR-DSK-037): đơn vị mua của mặt hàng đang chọn.
export default {
	name: "StockIssueExtra",
	onNew: true, // hiện cả khi bản ghi chưa lưu
	props: { name: { type: String, default: "" }, doc: { type: Object, default: () => ({}) }, readOnly: Boolean, live: { type: Object, default: null }, version: { type: String, default: "" } },
	setup(props) {
		const item = ref(null);
		useLive(props, async (fresh) => {
			const code = (props.live || props.doc).item;
			const rows = code ? await getList("NC Item", { name: code }, ["item_name", "uom"], { limit_page_length: 1 }).catch(() => []) : [];
			if (fresh()) item.value = rows[0] || null;
		});
		return { item, __ };
	},
};
</script>
