<template>
	<section v-if="s" class="card" style="flex:1 1 480px">
		<h2>{{ __("Tóm tắt") }}</h2>
		<p>{{ __("{0} mẫu mỗi năm.", [n0(s.samples_per_year)]) }} {{ s.mode === "equal" ? __("Phí chia đều cho các dịch vụ.") : s.mode === "custom" ? __("Phí chia theo tỷ lệ riêng.") : "" }}</p>
		<p v-if="s.message" class="note w">{{ s.message }}</p>
		<div v-if="s.shares.length" class="tw"><table class="t"><thead><tr><th>{{ __("Dịch vụ") }}</th><th class="num">{{ __("Tỷ lệ phí") }}</th></tr></thead>
			<tbody><tr v-for="r in s.shares" :key="r.technical_service"><td><NcName :name="r.technical_service_label" :code="r.technical_service" /></td><td class="num">{{ pc(r.share_pct) }}</td></tr></tbody></table></div>
	</section>
</template>

<script>
import { onMounted, ref } from "vue";
import NcName from "../../components/NcName.vue";
import { call } from "../../api.js";
import { withNames } from "../../names.js";
import { n0, pc } from "../../format.js";
import { __ } from "../../i18n.js";

// Dưới form chương trình ngoại kiểm (SCR-DSK-034): qc_plan.eqa_summary.
export default {
	name: "EqaExtra",
	components: { NcName },
	props: { name: { type: String, required: true }, doc: { type: Object, required: true } },
	setup(props) {
		const s = ref(null);
		onMounted(async () => {
			const r = await call("normcore.api.qc_plan.eqa_summary", { program: props.doc }).catch(() => null);
			if (r) s.value = { ...r, shares: await withNames(r.shares, ["technical_service"]) };
		});
		return { s, n0, pc, __ };
	},
};
</script>
