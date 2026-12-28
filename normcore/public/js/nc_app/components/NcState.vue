<template>
	<div class="nc-state" :aria-busy="state === 'loading' ? 'true' : 'false'">
		<div v-if="state === 'loading'" class="card" role="status">
			<p class="mut">{{ __("Đang tải…") }}</p>
		</div>
		<div v-else-if="state === 'empty'" class="card">
			<p>{{ message }}</p>
			<slot />
		</div>
		<div v-else-if="state === 'error'" class="note e" role="alert">
			<p>{{ message }}</p>
			<button type="button" class="btn" @click="$emit('retry')">{{ __("Thử lại") }}</button>
		</div>
		<div v-else-if="state === 'perm'" class="note w" role="alert">
			<p>{{ __("Bạn không có quyền xem phần này. Liên hệ Quản trị nếu cần.") }}</p>
			<a href="#chon">{{ __("Chọn vai khác") }}</a>
		</div>
		<div v-else-if="state === 'wip'" class="note">
			<p>{{ __("Màn hình này đang hoàn thiện.") }}</p>
			<a v-if="deskUrl" :href="deskUrl" target="_blank" rel="noopener">{{ __("Mở trên Desk") }}</a>
		</div>
	</div>
</template>

<script>
import { __ } from "../i18n.js";

// 5 trạng thái dùng chung (UI mục 3): loading, empty, error, perm, wip (+ chỉ đọc do màn hình tự hiện nhãn).
export default {
	name: "NcState",
	props: { state: { type: String, required: true }, message: { type: String, default: "" }, deskUrl: { type: String, default: "" } },
	emits: ["retry"],
	setup: () => ({ __ }),
};
</script>
