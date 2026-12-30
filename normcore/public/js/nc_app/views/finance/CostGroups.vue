<template>
	<details v-for="g in groups" :key="g.component">
		<summary><b>{{ g.label }}</b> · {{ dg(g.total) }}</summary>
		<div v-for="s in g.steps" :key="s.step_id || 'chung'">
			<h4>{{ s.step_label }} <span class="mut">· {{ dg(s.total) }}</span></h4>
			<CostLines :lines="s.lines" />
		</div>
	</details>
	<p v-if="!groups.length" class="mut">{{ __("Không có chi phí trực tiếp.") }}</p>
</template>

<script>
import CostLines from "./CostLines.vue";
import { dg } from "../../format.js";
import { __ } from "../../i18n.js";

// Chi phí trực tiếp: thành phần → bước → dòng.
export default { name: "CostGroups", components: { CostLines }, props: { groups: { type: Array, required: true } }, setup: () => ({ dg, __ }) };
</script>
