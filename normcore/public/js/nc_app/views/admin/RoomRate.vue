<template>
	<section v-if="rate !== null" class="card" style="flex:1 1 320px"><h2>{{ __("Đơn giá phòng") }}</h2><p>{{ dg(rate) }}/{{ __("giờ") }}</p></section>
</template>

<script>
import { onMounted, ref } from "vue";
import { call } from "../../api.js";
import { dg } from "../../format.js";
import { __ } from "../../i18n.js";

// Dưới form phòng: equipment.get_room_rate (máy chủ tính).
export default {
	name: "RoomRate",
	props: { name: { type: String, required: true } },
	setup(props) {
		const rate = ref(null);
		onMounted(async () => (rate.value = ((await call("normcore.api.equipment.get_room_rate", { room: props.name }).catch(() => null)) || { hourly_rate: null }).hourly_rate));
		return { rate, dg, __ };
	},
};
</script>
