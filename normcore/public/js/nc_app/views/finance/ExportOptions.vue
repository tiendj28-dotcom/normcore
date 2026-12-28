<template>
	<NcScreen :title="__('Xuất hồ sơ')" :sub="__('Tải từng biểu hoặc cả bộ hồ sơ của một lần tính giá.')" :state="state" :error="error" :read-only="readOnly" @retry="reload">
		<section class="card" style="flex:1 1 560px">
			<label>{{ __("Lần tính giá") }}
				<select v-model="run"><option value="">—</option><option v-for="r in runs" :key="r.name" :value="r.name">{{ r.title || r.name }} · {{ r.status }}</option></select>
			</label>
			<p v-if="note" class="note e" role="alert">{{ note }}</p>
			<template v-if="opts">
				<label v-if="opts.service_costs.length">{{ __("Dịch vụ (cho biểu theo dịch vụ)") }}
					<select v-model="sc"><option value="">—</option><option v-for="s in opts.service_costs" :key="s.name" :value="s.name">{{ s.service_name }} · {{ s.department }}</option></select>
				</label>
				<label v-if="opts.norm_sets.length">{{ __("Bộ định mức (cho biểu định mức)") }}
					<select v-model="ns"><option value="">—</option><option v-for="n in opts.norm_sets" :key="n.name" :value="n.name">{{ n.name }}</option></select>
				</label>
				<div class="tw"><table class="t">
					<thead><tr><th>{{ __("Biểu") }}</th><th></th></tr></thead>
					<tbody><tr v-for="o in opts.options" :key="o.file_type">
						<td>{{ o.label }}<span v-if="!o.enabled" class="mut sm"> · {{ o.reason }}</span></td>
						<td><a v-if="o.enabled && ready(o)" class="b" :href="url(o)">{{ __("Tải") }}</a><span v-else-if="o.enabled" class="mut sm">{{ __("Chọn nguồn ở trên") }}</span></td>
					</tr></tbody>
				</table></div>
				<button v-if="!readOnly && opts.source.run_locked" type="button" class="b p" :disabled="busy" @click="bundle">{{ __("Xuất cả bộ hồ sơ") }}</button>
			</template>
		</section>
	</NcScreen>
</template>

<script>
import { computed, ref, watch } from "vue";
import NcScreen from "../../components/NcScreen.vue";
import { call, getList } from "../../api.js";
import { useLoad, toast } from "../../load.js";
import { __ } from "../../i18n.js";

// tc.gia.xh (SCR-DSK-028): export.get_export_options; tải từng biểu qua export.export_file (GET), cả bộ qua export_bundle (chạy nền).
export default {
	name: "ExportOptions",
	components: { NcScreen },
	props: { readOnly: Boolean },
	setup() {
		const { state, data, error, reload } = useLoad(() => getList("NC Costing Run", null, ["name", "title", "status"], { order_by: "modified desc" }));
		const run = ref("");
		const opts = ref(null);
		const sc = ref("");
		const ns = ref("");
		const note = ref("");
		const busy = ref(false);
		watch(run, async (v) => {
			opts.value = null;
			sc.value = ns.value = note.value = "";
			if (!v) return;
			try {
				opts.value = await call("normcore.api.export.get_export_options", { run: v });
			} catch (e) {
				note.value = e.message;
			}
		});
		return {
			state, error, reload, run, opts, sc, ns, note, busy, runs: computed(() => data.value || []),
			ready: (o) => !o.needs || (o.needs === "service_cost" ? !!sc.value : !!ns.value),
			url: (o) => {
				const q = new URLSearchParams({ file_type: o.file_type, run: run.value });
				if (o.needs === "service_cost") q.set("service_cost", sc.value);
				if (o.needs === "norm_set") q.set("norm_set", ns.value);
				return "/api/method/normcore.api.export.export_file?" + q.toString();
			},
			bundle: async () => {
				busy.value = true;
				note.value = "";
				try {
					const r = await call("normcore.api.export.export_bundle", { run: run.value });
					toast(r && r.running ? __("Bộ hồ sơ đang được tạo") : __("Đã xếp hàng tạo bộ hồ sơ"));
				} catch (e) {
					note.value = e.message;
				} finally {
					busy.value = false;
				}
			},
			__,
		};
	},
};
</script>
