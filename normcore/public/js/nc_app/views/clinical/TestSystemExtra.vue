<template>
	<section v-if="s" class="card" style="flex:1 1 420px">
		<h2>{{ __("Tình trạng") }}</h2>
		<p v-if="stopping" class="note w">{{ __("Lưu xong, hệ thống này không vào các lần tính giá mới; lần tính đã có giữ nguyên.") }}</p>
		<p v-if="needMinutes" class="note w">{{ __("Thiết bị chính phân bổ theo phút chiếm máy: phải nhập số phút máy cho mỗi kết quả.") }}</p>
		<p v-for="w in s.warnings" :key="w.code" class="note w">{{ w.message }}</p>
		<dl class="kv"><div v-for="i in s.items" :key="i.key"><dt>{{ i.label }}</dt><dd>{{ i.message }}</dd></div></dl>
		<template v-if="volumes.length"><h3>{{ __("Sản lượng đã khai") }}</h3>
			<ul><li v-for="v in volumes" :key="v.name"><a :href="recordOf('NC Test System Volume', v.name)">{{ v.fiscal_year }} · {{ v.scenario }}</a></li></ul></template>
		<div class="acts">
			<a class="b s" :href="'#xn.cl/' + (plan ? encodeURIComponent(plan) : '+test_system=' + encodeURIComponent(name))">{{ plan ? __("Mở kế hoạch chất lượng") : __("Lập kế hoạch chất lượng") }}</a>
			<a v-if="canOpen('xn.dm')" class="b s" href="#xn.dm">{{ __("Định mức một kết quả") }}</a>
		</div>
	</section>
	<ClsNormAi :name="name" :read-only="readOnly" />
</template>

<script>
import { computed, ref } from "vue";
import ClsNormAi from "./ClsNormAi.vue";
import { canOpen, recordOf } from "../../routes.js";
import { useLive } from "./useLive.js";
import { call, getList } from "../../api.js";
import { __ } from "../../i18n.js";

// Dưới form hệ thống xét nghiệm (FR-CLS-007): test_system.get_status, liên kết kế hoạch, gợi ý AI.
export default {
	name: "TestSystemExtra",
	components: { ClsNormAi },
	props: { name: { type: String, required: true }, doc: { type: Object, default: () => ({}) }, readOnly: Boolean, live: { type: Object, default: null }, version: { type: String, default: "" } },
	setup(props) {
		const s = ref(null);
		const plan = ref("");
		const volumes = ref([]);
		const basis = ref("");
		let machine = null;
		let saved = null;
		useLive(props, async (fresh) => {
			const now = (props.live || props.doc).main_equipment || "";
			if (now !== machine) {
				machine = now;
				const eq = now ? (await getList("NC Equipment", { name: now }, ["allocation_basis"]).catch(() => []))[0] : null;
				if (machine === now) basis.value = eq ? eq.allocation_basis : "";
			}
			if (saved === props.version || !fresh()) return; // tình trạng chỉ đổi sau khi lưu
			saved = props.version;
			s.value = await call("normcore.api.test_system.get_status", { test_system: props.name }).catch(() => null);
			plan.value = ((await getList("NC QC Plan", { test_system: props.name }, ["name"]).catch(() => []))[0] || {}).name || "";
			volumes.value = await getList("NC Test System Volume", { test_system: props.name }, ["name", "fiscal_year", "scenario"], { order_by: "fiscal_year desc" }).catch(() => []);
		});
		return {
			canOpen,
			s, plan, volumes, recordOf, __,
			stopping: computed(() => !!props.live && props.live.status === "Ngừng dùng" && props.doc.status === "Đang dùng"),
			needMinutes: computed(() => basis.value === "Phút chiếm máy" && !(props.live || props.doc).machine_minutes_per_case),
		};
	},
};
</script>
