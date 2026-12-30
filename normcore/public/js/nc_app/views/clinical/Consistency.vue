<template>
	<div>
		<h2>{{ __("Kiểm tra nhất quán") }}</h2>
		<p class="mut">{{ __("Tìm chỗ lệch giữa phần chuẩn bị, các bước và nguồn lực; AI đối chiếu với chống chỉ định khi được bật. Không sửa gì vào quy trình.") }}</p>
		<p v-if="note" class="note e pre" role="alert">{{ note }}</p>
		<button type="button" class="b s" :disabled="busy" @click="check">{{ busy ? __("Đang kiểm tra…") : __("Kiểm tra") }}</button>
		<div v-if="r" class="note" :class="found ? 'w' : 'i'" role="status">
			<strong>{{ found ? __("Có {0} điểm cần xem", [found]) : __("Không thấy điểm lệch nào") }}</strong> <small class="mut">{{ ngayGio(r.checked_on) }}</small>
			<ul v-if="found"><li v-for="(i, k) in r.rule_issues" :key="'r' + k">{{ i.message || i.label }}</li><li v-for="(i, k) in r.ai.issues || []" :key="'a' + k">{{ i.message }} <small class="mut">{{ i.step_id || "" }}</small></li></ul>
			<p v-if="r.ai.message" class="mut">{{ r.ai.message }}</p>
			<p v-else-if="r.ai.status === 'disabled'" class="mut">{{ __("AI đang tắt nên chưa đối chiếu với chống chỉ định.") }}</p>
		</div>
	</div>
</template>

<script>
import { computed, ref } from "vue";
import { call } from "../../api.js";
import { useWork } from "../../load.js";
import { ngayGio } from "../../format.js";
import { __ } from "../../i18n.js";

// Kiểm nhất quán bản nháp (FR-AI-006, UC-005 bước 6): procedure.check_consistency.
export default {
	name: "Consistency",
	props: { procedure: { type: String, required: true } },
	setup(props) {
		const r = ref(null);
		const { busy, note, work } = useWork();
		return { r, busy, note, ngayGio, __, found: computed(() => r.value.rule_issues.length + (r.value.ai.issues || []).length), check: () => work(async () => (r.value = await call("normcore.api.procedure.check_consistency", { procedure: props.procedure }))) };
	},
};
</script>
