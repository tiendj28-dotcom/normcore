<template>
	<section v-if="chain" class="card" style="flex:1 1 480px">
		<h2>{{ __("Tình trạng từ quy trình tới giá") }}</h2>
		<div v-for="i in items" :key="i.key">
			<h3>{{ i.label }} <span v-for="b in i.badges" :key="b" class="tag">{{ b.label || b }}</span></h3>
			<p v-if="!i.rows.length" class="mut">{{ i.message || "—" }}</p>
			<div v-else class="tw"><table class="t"><tbody><tr v-for="r in i.rows" :key="r.department">
				<td>{{ r.department_name }}</td><td>{{ r.state === "no_permission" ? __("Không có quyền xem") : r.status }} <span v-for="b in r.badges" :key="b" class="tag w">{{ b.label || b }}</span></td><td>{{ r.date ? ngay(r.date) : "" }}</td>
				<td><a v-if="r.href" class="b s" :href="r.href">{{ __("Mở") }}</a></td></tr></tbody></table></div>
		</div>
	</section>
	<section v-if="sys && sys.is_paraclinical" class="card" style="flex:1 1 420px">
		<h2>{{ __("Hệ thống xét nghiệm") }}</h2>
		<div v-for="x in sys.departments" :key="x.department">
			<h3>{{ x.department_name }}</h3>
			<p v-if="x.warning" class="note w">{{ __("Tổng tỷ lệ sản lượng là {0}%, phải bằng 100%.", [n2(x.total_share)]) }}</p>
			<ul><li v-for="s in x.systems" :key="s.name">{{ s.name }} · {{ s.equipment_name || "—" }} · {{ n2(s.volume_share_pct) }}% · {{ s.status }}</li></ul>
		</div>
		<p v-if="!sys.departments.length" class="mut">{{ __("Chưa có hệ thống xét nghiệm nào.") }}</p>
	</section>
</template>

<script>
import { computed, onMounted, ref } from "vue";
import { call } from "../../api.js";
import { screenOf } from "../../routes.js";
import { n2, ngay } from "../../format.js";
import { __ } from "../../i18n.js";

// Dưới form dịch vụ kỹ thuật (SCR-DSK-006): service.get_chain_status, test_system.get_service_systems.
export default {
	name: "ServiceExtra",
	props: { name: { type: String, required: true } },
	setup(props) {
		const chain = ref(null);
		const sys = ref(null);
		onMounted(async () => {
			chain.value = await call("normcore.api.service.get_chain_status", { service: props.name }).catch(() => null);
			sys.value = await call("normcore.api.test_system.get_service_systems", { service: props.name }).catch(() => null);
		});
		return {
			chain, sys, n2, ngay, __,
			// Mục "Giá đã duyệt" đã có bảng riêng ngay trên form.
			items: computed(() => chain.value.items.filter((i) => i.key !== "price").map((i) => ({ ...i, rows: i.rows.map((r) => ({ ...r, href: r.name ? screenOf(r.doctype, r.name) : "" })) }))),
		};
	},
};
</script>
