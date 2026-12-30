<template>
	<section v-if="s" class="card" style="flex:1 1 420px">
		<h2>{{ __("Tình trạng") }}</h2>
		<p v-for="w in s.warnings" :key="w.code" class="note w">{{ w.message }}</p>
		<dl class="kv"><div v-for="i in s.items" :key="i.key"><dt>{{ i.label }}</dt><dd>{{ i.message }}</dd></div></dl>
		<div class="acts">
			<a class="b s" :href="'#xn.cl/' + (plan ? encodeURIComponent(plan) : '+')">{{ plan ? __("Mở kế hoạch chất lượng") : __("Lập kế hoạch chất lượng") }}</a>
			<a class="b s" href="#xn.dm">{{ __("Định mức một kết quả") }}</a>
		</div>
	</section>
	<ClsNormAi :name="name" :read-only="readOnly" />
</template>

<script>
import { onMounted, ref } from "vue";
import ClsNormAi from "./ClsNormAi.vue";
import { call, getList } from "../../api.js";
import { __ } from "../../i18n.js";

// Dưới form hệ thống xét nghiệm (FR-CLS-007): test_system.get_status, liên kết kế hoạch, gợi ý AI.
export default {
	name: "TestSystemExtra",
	components: { ClsNormAi },
	props: { name: { type: String, required: true }, readOnly: Boolean },
	setup(props) {
		const s = ref(null);
		const plan = ref("");
		onMounted(async () => {
			s.value = await call("normcore.api.test_system.get_status", { test_system: props.name }).catch(() => null);
			plan.value = ((await getList("NC QC Plan", { test_system: props.name }, ["name"]).catch(() => []))[0] || {}).name || "";
		});
		return { s, plan, __ };
	},
};
</script>
