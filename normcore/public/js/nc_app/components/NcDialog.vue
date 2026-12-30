<template>
	<div class="dlg-back" @keydown.esc="$emit('close')">
		<div ref="box" class="card dlg" role="dialog" aria-modal="true" :aria-label="title" tabindex="-1">
			<h2>{{ title }}</h2>
			<slot />
			<p v-if="error" class="note e" role="alert">{{ error }}</p>
			<div class="bs">
				<button type="button" class="b" @click="$emit('close')">{{ cancelLabel || __("Hủy") }}</button>
				<button type="button" class="b p" :disabled="busy || !valid" @click="$emit('ok')">{{ okLabel }}</button>
			</div>
		</div>
	</div>
</template>

<script>
import { onMounted, ref } from "vue";
import { __ } from "../i18n.js";

// Hộp thoại lý do / xác nhận: Esc đóng, tiêu điểm vào hộp khi mở (UI mục 1).
export default {
	name: "NcDialog",
	props: {
		title: String,
		okLabel: String,
		cancelLabel: { type: String, default: "" },
		busy: Boolean,
		valid: { type: Boolean, default: true },
		error: { type: String, default: "" },
	},
	emits: ["close", "ok"],
	setup() {
		const box = ref(null);
		onMounted(() => box.value && box.value.focus());
		return { box, __ };
	},
};
</script>
