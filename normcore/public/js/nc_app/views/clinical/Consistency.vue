<template>
	<div>
		<h2>{{ __("Kiểm tra nhất quán") }}</h2>
		<p class="mut">{{ __("Tìm chỗ lệch giữa phần chuẩn bị, các bước và nguồn lực; AI đối chiếu với chống chỉ định khi được bật. Không sửa gì vào quy trình.") }}</p>
		<p v-if="note" class="note e pre" role="alert">{{ note }}</p>
		<button type="button" class="b s" :disabled="busy" @click="check">{{ busy ? __("Đang kiểm tra…") : r ? __("Kiểm tra lại") : __("Kiểm tra") }}</button>
		<div v-if="r" role="status">
			<p v-if="stale" class="note w">{{ __("Quy trình đã đổi từ lần kiểm tra này. Bấm Kiểm tra lại để có kết quả mới.") }}</p>
			<div class="note" :class="found ? 'w' : 'i'"><strong>{{ found ? __("Có {0} điểm cần xem", [found]) : __("Không thấy điểm lệch nào") }}</strong> <small class="mut">{{ ngayGio(r.checked_on) }}</small></div>
			<div v-for="g in groups" :key="g.kind">
				<h3>{{ g.title }} ({{ g.rows.length }})</h3>
				<ul class="ql"><li v-for="(i, k) in g.rows" :key="k" class="note w">{{ i.message }}
					<div v-if="(i.step_ids || []).length" class="acts"><button v-for="s in i.step_ids" :key="s" type="button" class="b s" @click="$emit('go', 'buoc-' + s, s)">{{ __("Đến bước {0}", [s]) }}</button></div></li></ul>
			</div>
			<template v-if="(r.ai.issues || []).length">
				<h3>{{ __("Có thể trái chống chỉ định") }} ({{ r.ai.issues.length }})</h3>
				<ul class="ql"><li v-for="(i, k) in r.ai.issues" :key="k" class="note w"><span class="tag">{{ __("AI") }}</span> {{ i.explanation || i.message }}
					<p v-if="i.excerpt" class="mut">{{ __("Chống chỉ định ghi: “{0}”", [i.excerpt]) }}</p>
					<div class="acts"><button type="button" class="b s" @click="$emit('go', placeOfIssue(i), stepOf(i))">{{ __("Đến chỗ cần xem") }}</button></div></li></ul>
			</template>
			<p v-if="+r.ai.rejected" class="mut">{{ __("Đã bỏ {0} ý của AI vì không đúng nguyên văn hoặc không rõ vị trí.", [r.ai.rejected]) }}</p>
			<p v-if="r.ai.message" class="mut">{{ r.ai.message }}</p>
			<p v-else-if="r.ai.status === 'disabled'" class="mut">{{ __("AI đang tắt nên chưa đối chiếu với chống chỉ định.") }}</p>
		</div>
	</div>
</template>

<script>
import { computed, ref } from "vue";
import { call } from "../../api.js";
import { useWork } from "../../load.js";
import { ngayGio } from "../../format.js";
import { __ } from "../../i18n.js";

const KINDS = [["missing_in_preparation", "Dùng ở các bước nhưng thiếu ở phần chuẩn bị"], ["unused_in_steps", "Có ở phần chuẩn bị nhưng không bước nào dùng"], ["no_preparation_step", "Thiếu giai đoạn Chuẩn bị"], ["no_performer", "Bước chưa có người thực hiện"]];
// Kiểm nhất quán bản nháp (FR-AI-006, UC-005 bước 6): procedure.check_consistency. `doc` là dữ liệu get_procedure đang hiện.
export default {
	name: "Consistency",
	props: { procedure: { type: String, required: true }, doc: { type: Object, required: true } },
	emits: ["go"],
	setup(props) {
		const r = ref(null);
		const seen = ref("");
		const { busy, note, work } = useWork();
		const stamp = () => JSON.stringify([props.doc.sections, props.doc.steps, props.doc.resources]);
		const stepOf = (i) => i.step_id || (props.doc.resources.find((x) => x.resource_row_id === i.resource_row_id) || {}).step_id || "";
		return {
			r, busy, note, ngayGio, stepOf, __,
			placeOfIssue: (i) => (i.section ? "phan-" + i.section : "buoc-" + stepOf(i)),
			stale: computed(() => !!r.value && seen.value !== stamp()),
			found: computed(() => r.value.rule_issues.length + (r.value.ai.issues || []).length),
			groups: computed(() => KINDS.map(([kind, title]) => ({ kind, title: __(title), rows: r.value.rule_issues.filter((i) => i.kind === kind) })).filter((g) => g.rows.length)),
			check: () =>
				work(async () => {
					const at = stamp();
					r.value = await call("normcore.api.procedure.check_consistency", { procedure: props.procedure });
					seen.value = at;
				}),
		};
	},
};
</script>
