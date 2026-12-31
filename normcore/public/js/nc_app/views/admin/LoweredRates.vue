<template>
	<section v-if="rows.length" class="card" style="flex:1 1 640px">
		<div class="note w"><strong>{{ __("Mức của đơn vị cao hơn mức nhà nước, khi tính giá dùng mức nhà nước") }}</strong><ul><li v-for="(x, i) in rows" :key="i">{{ x }}</li></ul></div>
	</section>
</template>

<script>
import { ref, watch } from "vue";
import { call } from "../../api.js";
import { __ } from "../../i18n.js";

// Dưới form Tham số vận hành (FR-ADM-008): đổi nhóm tự chủ thì thấy ngay các mức sẽ bị hạ, vẫn lưu được.
export default {
	name: "LoweredRates",
	inheritAttrs: false,
	props: { live: { type: Object, required: true } },
	setup(props) {
		const rows = ref([]);
		watch(() => props.live.autonomy_group, async (group) => {
			const found = group ? await call("normcore.api.allowance.get_lowered_rates", { group }).catch(() => []) : [];
			if (group === props.live.autonomy_group) rows.value = found;
		}, { immediate: true });
		return { rows, __ };
	},
};
</script>
