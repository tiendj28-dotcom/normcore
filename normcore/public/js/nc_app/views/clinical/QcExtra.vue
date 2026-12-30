<template>
	<section v-if="est" class="card" style="flex:1 1 320px">
		<h2>{{ __("Ước tính mỗi năm") }}</h2>
		<p>{{ __("Nội kiểm {0} test, chuẩn máy {1} test.", [n0(est.iqc_tests), n0(est.calibration_tests)]) }}</p>
		<p v-if="!est.complete" class="note w">{{ __("Kế hoạch chưa đủ dữ liệu nên số ước tính còn thiếu.") }}</p>
		<p v-if="warn && warn.warning" class="note w">{{ warn.message }}</p>
		<p><a class="b s" :href="'#xn.ht/' + encodeURIComponent(doc.test_system)">{{ __("Mở hệ thống xét nghiệm") }}</a></p>
	</section>
	<ClsNormAi v-if="doc.test_system" :name="doc.test_system" :read-only="readOnly" @changed="$emit('changed')" />
</template>

<script>
import { onMounted, ref } from "vue";
import ClsNormAi from "./ClsNormAi.vue";
import { call } from "../../api.js";
import { n0 } from "../../format.js";
import { __ } from "../../i18n.js";

// Dưới form kế hoạch chất lượng (SCR-DSK-033, FR-QC-007): số test ước tính, cảnh báo nội kiểm, gợi ý AI.
export default {
	name: "QcExtra",
	components: { ClsNormAi },
	props: { name: { type: String, required: true }, doc: { type: Object, required: true }, readOnly: Boolean },
	emits: ["changed"],
	setup(props) {
		const est = ref(null);
		const warn = ref(null);
		onMounted(async () => {
			est.value = await call("normcore.api.qc_plan.estimate_tests", { plan: props.doc }).catch(() => null);
			if (props.doc.test_system) warn.value = await call("normcore.api.qc_plan.missing_iqc_warning", { test_system: props.doc.test_system }).catch(() => null);
		});
		return { est, warn, n0, __ };
	},
};
</script>
