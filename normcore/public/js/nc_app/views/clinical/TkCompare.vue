<template>
	<NcScreen :title="__('So sánh phiên bản')" :sub="__('Chọn hai phiên bản cùng một quy trình để xem khác biệt.')" :state="state" :error="error" read-only @retry="reload">
		<section class="card" style="flex:1 1 560px">
			<form class="seg" @submit.prevent="run">
				<NcPicker v-model="proc" doctype="NC Clinical Procedure" :label="__('Quy trình')" />
				<label>{{ __("Phiên bản gốc") }} <select v-model="base"><option value="">—</option><option v-for="v in versions" :key="v.name" :value="v.name">v{{ v.version_no }} · {{ v.workflow_state }}</option></select></label>
				<label>{{ __("Phiên bản so") }} <select v-model="target"><option value="">—</option><option v-for="v in versions" :key="v.name" :value="v.name">v{{ v.version_no }} · {{ v.workflow_state }}</option></select></label>
				<button type="submit" class="b p" :disabled="!base || !target">{{ __("So sánh") }}</button>
			</form>
			<p v-if="err" class="note e" role="alert">{{ err }}</p>
			<template v-if="res">
				<p><NcName :name="res.base.service_name" :code="res.base.name" /> <span class="mut">v{{ res.base.version_no }}</span> → <NcName :name="res.target.service_name" :code="res.target.name" /> <span class="mut">v{{ res.target.version_no }}</span></p>
				<ul>
					<li v-for="l in summaryLines" :key="l">{{ l }}</li>
				</ul>
				<div class="tw">
					<table class="t">
						<thead><tr><th>{{ __("Mục") }}</th><th>{{ __("Trạng thái") }}</th></tr></thead>
						<tbody>
							<tr v-for="(r, i) in changes" :key="i"><td>{{ r.label }}</td><td><span class="tag" :class="r.status === 'removed' ? 'e' : r.status === 'added' ? 't' : 'w'">{{ STATUS[r.status] || r.status }}</span></td></tr>
							<tr v-if="!changes.length"><td colspan="2" class="mut">{{ __("Hai phiên bản giống nhau.") }}</td></tr>
						</tbody>
					</table>
				</div>
			</template>
		</section>
	</NcScreen>
</template>

<script>
import { computed, ref, watch } from "vue";
import NcScreen from "../../components/NcScreen.vue";
import NcName from "../../components/NcName.vue";
import NcPicker from "../../components/NcPicker.vue";
import { call } from "../../api.js";
import { __ } from "../../i18n.js";

// tk.ss (SCR-DSK-011): procedure.compare_versions; chỉ đọc. Tham số #tk.ss/<gốc>/<so>.
const STATUS = { added: "Thêm", removed: "Bỏ", changed: "Sửa" };
export default {
	name: "TkCompare",
	components: { NcScreen, NcName, NcPicker },
	props: { arg: { type: String, default: "" } },
	setup(props) {
		const [b0, t0] = (props.arg || "").split("/");
		const base = ref(b0 || "");
		const target = ref(t0 || "");
		const err = ref("");
		const proc = ref(b0 || "");
		const versions = ref([]);
		watch(proc, async (v) => {
			versions.value = [];
			if (!v) return;
			try {
				versions.value = await call("normcore.api.procedure.list_versions", { procedure: v });
			} catch (e) {
				err.value = e.message;
			}
		}, { immediate: true });
		const res = ref(null);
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
		const summaryLines = computed(() => {
			if (!res.value) return [];
			const sm = res.value.summary;
			return [["sections", "Phần"], ["steps", "Bước"], ["resources", "Nguồn lực"]].map(([k, lab]) => __("{0}: thêm {1}, bỏ {2}, sửa {3}", [__(lab), sm[k].added, sm[k].removed, sm[k].changed]));
		});
		const changes = computed(() => {
			if (!res.value) return [];
			const out = [];
			for (const [k, lab] of [["sections", "Phần"], ["steps", "Bước"], ["resources", "Nguồn lực"]]) {
				(res.value[k] || []).filter((r) => r.status && r.status !== "same").forEach((r) => out.push({ label: __(lab) + ": " + (r.label || r.step_id || r.resource_row_id || ""), status: r.status }));
			}
			return out;
		});
		return { proc, versions, base, target, res, err, run, changes, summaryLines, STATUS, state: ref("ok"), error: ref(""), reload: () => {}, __ };
	},
};
</script>
