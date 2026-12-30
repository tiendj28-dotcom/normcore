<template>
	<div v-if="total > 0" class="pgr">
		<span class="mut">{{ __("Dòng {0}–{1} trên {2}", [n0(start + 1), n0(Math.min(start + size, total)), n0(total)]) }}</span>
		<div class="bs">
			<button type="button" class="b s" :disabled="start <= 0" @click="$emit('go', Math.max(start - size, 0))">{{ __("‹ Trước") }}</button>
			<button type="button" class="b s" :disabled="start + size >= total" @click="$emit('go', start + size)">{{ __("Sau ›") }}</button>
		</div>
	</div>
</template>

<script>
import { n0 } from "../format.js";
import { __ } from "../i18n.js";

// Chân bảng phân trang (NORM-115 UI 2.5, C10): `go` trả vị trí dòng đầu của trang mới.
export default {
	name: "NcPager",
	props: { start: { type: Number, default: 0 }, size: { type: Number, default: 50 }, total: { type: Number, default: 0 } },
	emits: ["go"],
	setup: () => ({ n0, __ }),
};
</script>
