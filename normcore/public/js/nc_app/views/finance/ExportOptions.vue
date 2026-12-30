<template>
	<NcScreen :title="__('Xuất hồ sơ')" :sub="__('Tải từng biểu hoặc cả bộ hồ sơ của một lần tính giá.')" :state="state" :error="error" :read-only="readOnly" @retry="reload">
		<section class="card" style="flex:1 1 560px">
			<label>{{ __("Lần tính giá") }}
				<select v-model="run"><option value="">—</option><option v-if="run && !runs.some((r) => r.name === run)" :value="run">{{ run }}</option><option v-for="r in runs" :key="r.name" :value="r.name">{{ r.title || r.name }} · {{ r.name }} · {{ r.status }}</option></select>
			</label>
			<p v-if="note" class="note e pre" role="alert">{{ note }}</p>
			<template v-if="opts">
				<label v-if="costs.length">{{ __("Dịch vụ (cho biểu theo dịch vụ)") }}
					<select v-model="sc"><option value="">—</option><option v-for="s in costs" :key="s.name" :value="s.name">{{ s.service_name || s.service_code }} · {{ s.department }}</option></select>
				</label>
				<p v-if="failed" class="mut">{{ __("Ẩn {0} dịch vụ tính lỗi, không có số để xuất.", [failed]) }}</p>
				<label v-if="opts.norm_sets.length">{{ __("Bộ định mức (cho biểu định mức)") }}
					<select v-model="ns"><option value="">—</option><option v-for="n in opts.norm_sets" :key="n.name" :value="n.name">{{ n.name }}</option></select>
				</label>
				<p class="mut">{{ __("Biểu của một dịch vụ hoặc một bộ định mức cần chọn nguồn ở trên. Trưởng khoa tải bảng giải trình của dịch vụ khoa mình ở màn Bảng giải trình.") }}</p>
				<div class="tw"><table class="t">
					<thead><tr><th>{{ __("Biểu") }}</th><th></th></tr></thead>
					<tbody><tr v-for="o in opts.options.filter((x) => x.file_type !== 'bundle')" :key="o.file_type">
						<td>{{ o.label }}<span v-if="!o.enabled" class="mut sm"> · {{ o.reason }}</span></td>
						<td><button v-if="o.enabled && ready(o)" type="button" class="b s" :disabled="!!getting" @click="get(o)">{{ getting === o.file_type ? __("Đang tạo tệp…") : __("Tải") }}</button><span v-else-if="o.enabled" class="mut sm">{{ __("Chọn nguồn ở trên") }}</span></td>
					</tr></tbody>
				</table></div>
				<p class="note">{{ __("Bố cục các biểu theo Thông tư 21/2024/TT-BYT là bản tạm: Giả định — chờ xác nhận. Đối chiếu với mẫu chính thức trước khi nộp.") }}</p>
				<p class="mut">{{ __("Mỗi lần xuất được ghi vào nhật ký kiểm toán.") }}</p>
				<template v-if="opts.source.run_locked">
					<h2>{{ __("Cả bộ hồ sơ") }}</h2>
					<p v-if="last"><a :href="last.file_url">{{ __("Tải bộ hồ sơ gần nhất") }}</a> · {{ __("tạo lúc {0}", [ngayGio(last.creation)]) }}</p>
					<p v-else class="mut">{{ __("Chưa tạo bộ hồ sơ nào cho lần tính này.") }}</p>
					<p v-if="waiting" class="note" role="status">{{ __("Đang đóng gói bộ hồ sơ, xong sẽ hiện liên kết tải ở đây.") }}</p>
					<p v-if="failure" class="note e pre" role="alert">{{ __("Đóng gói lần gần nhất bị lỗi: {0}", [failure]) }}</p>
					<button v-if="!readOnly" type="button" class="b p" :disabled="busy || waiting" @click="bundle">{{ last ? __("Tạo lại bộ hồ sơ") : __("Xuất cả bộ hồ sơ") }}</button>
				</template>
			</template>
		</section>
	</NcScreen>
</template>

<script>
import { computed, ref, watch } from "vue";
import NcScreen from "../../components/NcScreen.vue";
import { call, getList } from "../../api.js";
import { useJob, useLoad, useWork, toast } from "../../load.js";
import { download } from "../../upload.js";
import { ngayGio } from "../../format.js";
import { __ } from "../../i18n.js";

const API = "normcore.api.export.";
// tc.gia.xh/<lần tính> (SCR-DSK-028; NORM-115 T62): tải từng biểu, hoặc đóng gói cả bộ chạy nền rồi hỏi get_bundle_status tới khi xong.
export default {
	name: "ExportOptions",
	components: { NcScreen },
	props: { arg: { type: String, default: "" }, readOnly: Boolean },
	setup(props) {
		const { state, data, error, reload } = useLoad(() => getList("NC Costing Run", null, ["name", "title", "status"], { order_by: "modified desc", limit_page_length: 0 }));
		const run = ref(props.arg);
		const opts = ref(null);
		const sc = ref("");
		const ns = ref("");
		const last = ref(null);
		const waiting = ref(false);
		const failure = ref("");
		const getting = ref("");
		const { busy, note, work } = useWork();
		const job = useJob();
		const costs = computed(() => ((opts.value && opts.value.service_costs) || []).filter((s) => s.calc_status !== "Lỗi"));
		async function status(name) {
			const r = await call(API + "get_bundle_status", { run: name });
			if (name === run.value) ((last.value = r.bundle), (failure.value = r.error), (waiting.value = r.running));
			return r;
		}
		const poll = (name) =>
			work(async () => {
				await job(async () => (name !== run.value || !(await status(name)).running ? { status: "done" } : { status: "running" }));
				if (name === run.value && last.value && !failure.value) toast(__("Đã tạo xong bộ hồ sơ"));
			});
		watch(() => props.arg, (v) => v && (run.value = v));
		watch(run, (v) => {
			opts.value = last.value = null;
			sc.value = ns.value = note.value = failure.value = "";
			waiting.value = false;
			if (!v) return;
			work(async () => {
				const r = await call(API + "get_export_options", { run: v });
				if (v !== run.value) return;
				opts.value = r;
				last.value = r.bundle;
				if (costs.value.length === 1) sc.value = costs.value[0].name;
				if (r.norm_sets.length === 1) ns.value = r.norm_sets[0].name;
				if (r.source.run_locked && (await status(v)).running) poll(v);
			});
		}, { immediate: true });
		return {
			state, error, reload, run, opts, sc, ns, note, busy, last, waiting, failure, getting, costs, ngayGio, __,
			runs: computed(() => data.value || []),
			failed: computed(() => (opts.value ? opts.value.service_costs.length - costs.value.length : 0)),
			ready: (o) => !o.needs || (o.needs === "service_cost" ? !!sc.value : !!ns.value),
			get: async (o) => {
				getting.value = o.file_type;
				const args = { file_type: o.file_type, run: run.value };
				if (o.needs === "service_cost") args.service_cost = sc.value;
				if (o.needs === "norm_set") args.norm_set = ns.value;
				await work(() => download(API + "export_file", args));
				getting.value = "";
			},
			bundle: async () => {
				const name = run.value;
				failure.value = "";
				const r = await work(() => call(API + "export_bundle", { run: name }));
				if (!r) return;
				waiting.value = true;
				poll(name);
			},
		};
	},
};
</script>
