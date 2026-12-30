<template>
	<div class="nc-state cols" :aria-busy="state === 'loading' ? 'true' : 'false'">
		<div v-if="state === 'loading'" class="card" role="status" style="flex:1 1 100%">
			<span class="vh">{{ __("Đang tải…") }}</span>
			<div aria-hidden="true"><i class="sk h"></i><i v-for="n in 6" :key="n" class="sk"></i></div>
		</div>
		<div v-else-if="state === 'empty'" class="card">
			<p>{{ message }}</p>
			<slot />
		</div>
		<div v-else-if="state === 'error'" class="note e" role="alert">
			<p class="pre">{{ message || __("Chưa tải được dữ liệu.") }}</p>
			<button type="button" class="b mt8" @click="$emit('retry')">{{ __("Thử lại") }}</button>
		</div>
		<div v-else-if="state === 'perm'" class="note w" role="alert">
			<p>{{ __("Bạn không có quyền xem phần này. Liên hệ Quản trị nếu cần.") }}</p>
			<a href="#chon">{{ __("Chọn vai khác") }}</a>
		</div>
		<div v-else-if="state === 'wip'" class="note">
			<p>{{ __("Không có màn hình này.") }}</p>
			<a href="#chon">{{ __("Về màn hình chọn vai") }}</a>
		</div>
	</div>
</template>

<script>
import { __ } from "../i18n.js";

// Trạng thái dùng chung (UI mục 3): khung chờ có bố cục (NORM-115 G25), rỗng, lỗi, không có quyền, không có màn hình.
export default {
	name: "NcState",
	props: { state: { type: String, required: true }, message: { type: String, default: "" } },
	emits: ["retry"],
	setup: () => ({ __ }),
};
</script>
