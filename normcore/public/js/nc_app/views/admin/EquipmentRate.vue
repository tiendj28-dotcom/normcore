<template>
	<section v-if="v" class="card" style="flex:1 1 360px">
		<h2>{{ __("Chi phí và đơn giá tham khảo") }}</h2>
		<p class="mut">{{ __("Tính theo ngày {0}, không lưu.", [ngay(v.on)]) }}</p>
		<dl class="kv">
			<div><dt>{{ __("Khấu hao năm") }}</dt><dd>{{ dg(v.annual_depreciation) }}</dd></div>
			<div><dt>{{ __("Chi phí máy năm") }}</dt><dd>{{ dg(v.annual_machine_cost) }}</dd></div>
			<div><dt>{{ __("Tổng chi phí thiết bị năm") }}</dt><dd>{{ dg(v.annual_equipment_cost) }}</dd></div>
			<div v-if="v.hourly_rate != null"><dt>{{ __("Đơn giá giờ máy") }}</dt><dd>{{ dg(v.hourly_rate) }}</dd></div>
		</dl>
		<p v-if="v.hourly_rate == null" class="mut">{{ __("Đơn giá theo kết quả hoặc theo phút được tính trong lần tính giá.") }}</p>
		<p v-if="v.expired" class="note w">{{ __("Thiết bị đã hết thời gian khấu hao.") }}</p>
	</section>
</template>

<script>
import { onMounted, ref } from "vue";
import { call } from "../../api.js";
import { dg, ngay } from "../../format.js";
import { __ } from "../../i18n.js";

// Dưới form thiết bị (FR-RES-006, 007): equipment.get_indicative_rate.
export default {
	name: "EquipmentRate",
	props: { name: { type: String, required: true } },
	setup(props) {
		const v = ref(null);
		onMounted(async () => (v.value = await call("normcore.api.equipment.get_indicative_rate", { equipment: props.name }).catch(() => null)));
		return { v, dg, ngay, __ };
	},
};
</script>
