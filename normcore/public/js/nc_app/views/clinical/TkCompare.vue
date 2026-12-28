<template>
	<NcScreen :title="__('So sánh phiên bản')" :sub="__('Chọn hai phiên bản cùng một quy trình để xem khác biệt.')" :state="state" :error="error" read-only @retry="reload">
		<section class="card" style="flex:1 1 560px">
			<form class="seg" @submit.prevent="run">
				<label>{{ __("Phiên bản gốc") }} <input v-model="base" type="text" /></label>
				<label>{{ __("Phiên bản so") }} <input v-model="target" type="text" /></label>
				<button type="submit" class="b p" :disabled="!base || !target">{{ __("So sánh") }}</button>
			</form>
			<p v-if="err" class="note e" role="alert">{{ err }}</p>
			<template v-if="res">
				<p>{{ res.base.name }} (v{{ res.base.version_no }}) → {{ res.target.name }} (v{{ res.target.version_no }}):
					{{ res.summary.sections }} {{ __("phần") }}, {{ res.summary.steps }} {{ __("bước") }}, {{ res.summary.resources }} {{ __("nguồn lực") }}</p>
				<div class="tw">
					<table class="t">
						<thead><tr><th>{{ __("Mục") }}</th><th>{{ __("Trạng thái") }}</th></tr></thead>
						<tbody>
							<tr v-for="(r, i) in changes" :key="i"><td>{{ r.label }}</td><td><span class="tag" :class="r.status === 'removed' ? 'e' : r.status === 'added' ? 't' : 'w'">{{ r.status }}</span></td></tr>
							<tr v-if="!changes.length"><td colspan="2" class="mut">{{ __("Hai phiên bản giống nhau.") }}</td></tr>
						</tbody>
					</table>
				</div>
			</template>
		</section>
	</NcScreen>
</template>

<script>
import { computed, ref } from "vue";
import NcScreen from "../../components/NcScreen.vue";
import { call } from "../../api.js";
import { __ } from "../../i18n.js";

// tk.ss (SCR-DSK-011): procedure.compare_versions; chỉ đọc. Tham số #tk.ss/<gốc>/<so>.
export default {
	name: "TkCompare",
	components: { NcScreen },
	props: { arg: { type: String, default: "" } },
	setup(props) {
		const [b0, t0] = (props.arg || "").split("/");
		const base = ref(b0 || "");
		const target = ref(t0 || "");
		const res = ref(null);
		const err = ref("");
		async function run() {
			err.value = "";
			res.value = null;
			try {
				res.value = await call("normcore.api.procedure.compare_versions", { base: base.value, target: target.value });
			} catch (e) {
				err.value = e.message;
			}
		}
		if (b0 && t0) run();
		const changes = computed(() => {
			if (!res.value) return [];
			const out = [];
			for (const [k, lab] of [["sections", "Phần"], ["steps", "Bước"], ["resources", "Nguồn lực"]]) {
				(res.value[k] || []).filter((r) => r.status && r.status !== "same").forEach((r) => out.push({ label: __(lab) + ": " + (r.label || r.step_id || r.resource_row_id || ""), status: r.status }));
			}
			return out;
		});
		return { base, target, res, err, run, changes, state: ref("ok"), error: ref(""), reload: () => {}, __ };
	},
};
</script>
