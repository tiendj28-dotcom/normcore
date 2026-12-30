<template>
	<section v-if="est" class="card" style="flex:1 1 320px">
		<h2>{{ __("Ước tính mỗi năm") }}</h2>
		<p v-if="sys" class="mut">{{ __("Dịch vụ {0}, khoa {1}, nhóm {2}", [sys.technical_service_label || sys.technical_service, sys.department_label || sys.department, sys.group || "—"]) }}</p>
		<p>{{ __("Nội kiểm {0} test, chuẩn máy {1} test.", [n0(est.iqc_tests), n0(est.calibration_tests)]) }}</p>
		<p class="mut">{{ __("Dùng khi sản lượng chưa có số test nội kiểm, chuẩn máy thực tế.") }}</p>
		<p v-if="!est.complete" class="note w">{{ __("Kế hoạch chưa đủ dữ liệu nên số ước tính còn thiếu.") }}</p>
		<p v-if="warn && warn.warning" class="note w">{{ warn.message }}</p>
		<p v-if="now.test_system"><a class="b s" :href="'#xn.ht/' + encodeURIComponent(now.test_system)">{{ __("Mở hệ thống xét nghiệm") }}</a></p>
	</section>
	<ClsNormAi v-if="name && doc.test_system" :name="doc.test_system" :read-only="readOnly" @changed="$emit('changed')" />
</template>

<script>
import { computed, ref } from "vue";
import ClsNormAi from "./ClsNormAi.vue";
import { call, getList } from "../../api.js";
import { readNumber } from "../../fields.js";
import { withNames } from "../../names.js";
import { liveNumbers } from "./clinical.js";
import { useLive } from "./useLive.js";
import { n0 } from "../../format.js";
import { __ } from "../../i18n.js";

const NUMBERS = ["run_days_per_year", "levels", "runs_per_day", "qty_per_run", "shared_parameter_count", "points", "replicates", "calibrations_per_year", "cost_per_calibration"];
// Dưới form kế hoạch chất lượng (SCR-DSK-033, FR-QC-007): số test ước tính, cảnh báo nội kiểm, gợi ý AI.
export default {
	name: "QcExtra",
	onNew: true, // hiện cả khi bản ghi chưa lưu
	components: { ClsNormAi },
	props: { name: { type: String, default: "" }, doc: { type: Object, default: () => ({}) }, readOnly: Boolean, live: { type: Object, default: null }, version: { type: String, default: "" } },
	emits: ["changed"],
	setup(props) {
		const est = ref(null);
		const warn = ref(null);
		const sys = ref(null);
		const now = computed(() => props.live || props.doc);
		let seen = "";
		useLive(props, async (fresh) => {
			const plan = liveNumbers(now.value, NUMBERS, readNumber);
			const system = plan.test_system;
			const [e, w] = await Promise.all([
				call("normcore.api.qc_plan.estimate_tests", { plan }).catch(() => null),
				system && props.name ? call("normcore.api.qc_plan.missing_iqc_warning", { test_system: system }).catch(() => null) : null,
			]);
			if (!fresh()) return;
			est.value = e;
			warn.value = w;
			if (system === seen) return;
			sys.value = null;
			seen = system;
			if (!system) return;
			const row = (await withNames(await getList("NC Test System", { name: system }, ["technical_service", "department"]).catch(() => []), ["technical_service", "department"]))[0];
			const svc = row ? (await getList("NC Technical Service", { name: row.technical_service }, ["cls_group"]).catch(() => []))[0] : null;
			if (seen === system && row) sys.value = { ...row, group: svc ? svc.cls_group : "" };
		});
		return { est, warn, sys, now, n0, __ };
	},
};
</script>
