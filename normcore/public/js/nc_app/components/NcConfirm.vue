<template>
	<NcDialog :title="title" :ok-label="okLabel" :cancel-label="cancelLabel" :busy="busy" :valid="valid" :error="error" @close="$emit('close')" @ok="$emit('ok')">
		<p v-if="identity" class="id"><NcName :name="identity.name" :code="identity.code" :sub="identity.sub" /></p>
		<p v-if="consequence">{{ consequence }}</p>
		<div v-if="warnings && warnings.length" class="note w" role="status">
			<strong>{{ __("Cảnh báo ({0})", [warnings.length]) }}</strong>
			<ul><li v-for="(w, i) in warnings" :key="i">{{ w }}</li></ul>
		</div>
		<slot />
	</NcDialog>
</template>

<script>
import { __ } from "../i18n.js";
import NcDialog from "./NcDialog.vue";
import NcName from "./NcName.vue";

// Hộp xác nhận cho mọi hành động chuyển trạng thái hoặc không đảo ngược (NORM-115 UI 2.4).
// Ô nhập (ý kiến, lý do, kết luận...) đặt vào slot; `valid` do màn hình tính.
export default {
	name: "NcConfirm",
	components: { NcDialog, NcName },
	props: {
		title: String,
		okLabel: String,
		cancelLabel: { type: String, default: "" },
		consequence: { type: String, default: "" },
		identity: { type: Object, default: null }, // { name, code, sub }
		warnings: { type: Array, default: () => [] },
		busy: Boolean,
		valid: { type: Boolean, default: true },
		error: { type: String, default: "" },
	},
	emits: ["close", "ok"],
	setup() {
		return { __ };
	},
};
</script>
