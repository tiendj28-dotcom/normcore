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
		<p v-if="v.expired" class="note w">{{ __("Thiết bị đã hết thời gian khấu hao.") }} {{ v.expired_mode === "CONTINUE" ? __("Bộ tham số cho tiếp tục tính khấu hao.") : __("Bộ tham số không tính khấu hao nữa.") }}</p>
	</section>
	<section class="card" style="flex:1 1 420px">
		<h2>{{ __("Hồ sơ tuân thủ của thiết bị") }}</h2>
		<ul v-if="records.length"><li v-for="r in records" :key="r.name"><a :href="recordOf('NC Equipment Compliance', r.name)">{{ r.record_type }} · {{ r.record_code || r.name }}</a> <span class="mut">{{ __("hết hạn {0}", [ngay(r.expiry_date)]) }}</span> <span class="tag" :class="r.status === 'Còn hạn' ? 'p' : r.status === 'Hết hạn' ? 'e' : 'w'">{{ r.status }}</span></li></ul>
		<p v-else class="mut">{{ __("Chưa có hồ sơ nào.") }}</p>
		<a v-if="!readOnly" class="b s" :href="'#nl.hs/+equipment=' + encodeURIComponent(name)">{{ __("Thêm hồ sơ tuân thủ") }}</a>
	</section>
</template>

<script>
import { onMounted, ref, watch } from "vue";
import { recordOf } from "../../routes.js";
import { call, getList } from "../../api.js";
import { dg, ngay } from "../../format.js";
import { __ } from "../../i18n.js";

// Dưới form thiết bị (FR-RES-006, 007): equipment.get_indicative_rate.
export default {
	name: "EquipmentRate",
	props: { name: { type: String, required: true }, readOnly: Boolean, version: { type: String, default: "" } },
	setup(props) {
		const v = ref(null);
		const records = ref([]);
		const load = async () => {
			v.value = await call("normcore.api.equipment.get_indicative_rate", { equipment: props.name }).catch(() => null);
			records.value = await getList("NC Equipment Compliance", { equipment: props.name }, ["name", "record_code", "record_type", "expiry_date", "status"], { order_by: "expiry_date desc" }).catch(() => []);
		};
		onMounted(load);
		watch(() => props.version, load); // vừa lưu form
		return { v, records, recordOf, dg, ngay, __ };
	},
};
</script>
