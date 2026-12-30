<template>
	<ol class="chain" :aria-label="__('Tiến độ')">
		<li v-for="s in steps" :key="s.label" :class="s.state"><i aria-hidden="true"></i>{{ s.label }}<span class="vh">: {{ s.text }}</span></li>
	</ol>
</template>

<script>
import { computed } from "vue";
import { __ } from "../i18n.js";

const TEXT = { ok: "đã xong", doing: "đang làm", empty: "chưa có", no_permission: "không có quyền xem" };
// Thanh ba chặng Quy trình → Định mức → Giá (NORM-115 C7) từ `dots` của server.
// Quy trình đang soạn/duyệt, hoặc đã có giá thành nhưng chưa duyệt giá, là "đang làm".
export default {
	name: "NcChain",
	props: { dots: { type: Array, default: () => [] }, procedureState: { type: String, default: "" } },
	setup(props) {
		const st = (key) => (props.dots.find((d) => d.key === key) || {}).state || "empty";
		const steps = computed(() => {
			const price = st("price") === "ok" ? "ok" : st("cost") === "ok" ? "doing" : st("price");
			const proc = st("procedure") === "ok" ? "ok" : props.procedureState ? "doing" : st("procedure");
			return [
				[__("Quy trình"), proc],
				[__("Định mức"), st("norm_set")],
				[__("Giá"), price],
			].map(([label, state]) => ({ label, state, text: __(TEXT[state] || TEXT.empty) }));
		});
		return { steps, __ };
	},
};
</script>
