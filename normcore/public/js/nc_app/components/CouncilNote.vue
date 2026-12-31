<template>
	<div v-if="row" class="note">
		<strong>{{ __("Kết luận của hội đồng") }}</strong>
		<p>{{ row.by_name || row.by }} · {{ ngayGio(row.at) }}</p>
		<p class="pre">{{ row.text || "—" }}</p>
	</div>
</template>

<script>
import { ngayGio } from "../format.js";
import { __ } from "../i18n.js";

// Kết luận thẩm định của lần duyệt hiện tại: người, thời điểm, nội dung (N18). `row` do get_review trả.
export default { name: "CouncilNote", props: { row: { type: Object, default: null } }, setup: () => ({ ngayGio, __ }) };
</script>
