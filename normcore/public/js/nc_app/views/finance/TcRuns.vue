<template>
	<NcScreen :title="__('Các lần tính giá')" :sub="__('Chạy, khóa và xem kết quả từng lần tính. Số tiền do server tính.')" :state="state" :error="error" :read-only="readOnly" @retry="reload">
		<section class="card" style="flex:1 1 320px">
			<h2>{{ __("Lần tính") }}</h2>
			<ul class="ql">
				<li v-for="r in runs" :key="r.name">
					<button type="button" class="q" :class="{ on: sel === r.name }" :aria-pressed="sel === r.name" @click="sel = r.name">
						<b>{{ r.title || r.name }}</b><span>{{ r.fiscal_year }} · {{ r.status }}{{ r.status === "Đang tính" ? " · " + n0(r.progress) + "%" : "" }}</span>
					</button>
				</li>
			</ul>
			<p v-if="!runs.length" class="mut">{{ __("Chưa có lần tính giá nào.") }}</p>
		</section>
		<section class="card" style="flex:2 1 520px">
			<template v-if="cur">
				<h2>{{ cur.title || cur.name }} <span class="tag" :class="cur.status === 'Đã khóa' ? 'p' : cur.status === 'Tính lỗi' ? 'e' : 't'">{{ cur.status }}</span></h2>
				<p v-if="note" class="note e" role="alert">{{ note }}</p>
				<p v-if="msg" class="note">{{ msg }}</p>
				<div class="tw">
					<table class="t">
						<thead><tr><th>{{ __("Dịch vụ") }}</th><th>{{ __("Khoa") }}</th><th>{{ __("Tình trạng") }}</th><th class="num">{{ __("Giá thành đầy đủ") }}</th><th class="num">{{ __("Giá tính") }}</th><th class="num">{{ __("Giá làm tròn") }}</th><th></th></tr></thead>
						<tbody>
							<tr v-for="r in results" :key="r.name">
								<td>{{ r.service_name || r.service }}</td><td>{{ r.department_name || r.department }}</td><td>{{ r.calc_status }}</td>
								<td class="num">{{ dg(r.full_cost) }}</td><td class="num">{{ dg(r.calculated_price) }}</td><td class="num">{{ dg(r.rounded_price) }}</td>
								<td><a class="b" :href="'#tc.tg.gt/' + encodeURIComponent(r.name)">{{ __("Giải trình") }}</a></td>
							</tr>
							<tr v-if="!results.length"><td colspan="7" class="mut">{{ __("Lần tính này chưa có kết quả.") }}</td></tr>
						</tbody>
					</table>
				</div>
			</template>
			<p v-else class="mut">{{ __("Chọn một lần tính ở bên trái.") }}</p>
		</section>
		<template #act>
			<p>{{ hint }}</p>
			<div class="bs">
				<button type="button" class="b" :disabled="!cur || busy" @click="verify">{{ __("Kiểm ảnh chụp") }}</button>
				<button type="button" class="b" :disabled="!cur || busy" @click="dup">{{ __("Nhân bản") }}</button>
				<button v-if="cur && cur.status === 'Nháp'" type="button" class="b p" :disabled="busy" @click="start">{{ __("Chạy tính giá") }}</button>
				<button v-else type="button" class="b p" :disabled="!cur || cur.status !== 'Đã tính' || busy" @click="lock">{{ __("Khóa lần tính") }}</button>
			</div>
		</template>
	</NcScreen>
</template>

<script>
import { computed, ref, watch } from "vue";
import NcScreen from "../../components/NcScreen.vue";
import { call, getList } from "../../api.js";
import { useLoad, toast } from "../../load.js";
import { dg, n0 } from "../../format.js";
import { __ } from "../../i18n.js";

// tc.tg.kq (SCR-DSK-022): đọc NC Costing Run, costing.get_run_results; ghi qua start_costing, lock_run, verify_snapshot, duplicate_run.
export default {
	name: "TcRuns",
	components: { NcScreen },
	props: { readOnly: Boolean },
	setup() {
		const { state, data, error, reload } = useLoad(() =>
			getList("NC Costing Run", null, ["name", "title", "fiscal_year", "status", "progress"], { order_by: "modified desc" })
		);
		const sel = ref("");
		const detail = ref(null);
		const note = ref("");
		const msg = ref("");
		const busy = ref(false);
		const runs = computed(() => data.value || []);
		const cur = computed(() => runs.value.find((r) => r.name === sel.value) || null);
		async function loadResults() {
			detail.value = null;
			if (!sel.value) return;
			try {
				detail.value = await call("normcore.api.costing.get_run_results", { run: sel.value });
			} catch (e) {
				note.value = e.message;
			}
		}
		watch(sel, () => {
			note.value = msg.value = "";
			loadResults();
		});
		async function act(fn, done) {
			busy.value = true;
			note.value = msg.value = "";
			try {
				const out = await fn();
				if (done) toast(done);
				return out;
			} catch (e) {
				note.value = e.message;
			} finally {
				busy.value = false;
			}
		}
		const refresh = async () => {
			await reload();
			await loadResults();
		};
		return {
			state, error, reload, runs, cur, sel, note, msg, busy,
			results: computed(() => (detail.value ? detail.value.results : [])),
			hint: computed(() => (!cur.value ? __("Chọn một lần tính.") : cur.value.status === "Nháp" ? __("Chạy tính giá cho lần tính này.") : cur.value.status === "Đã tính" ? __("Khóa lần tính khi đã đối soát xong.") : __("Lần tính này không còn thao tác chạy hoặc khóa."))),
			start: async () => (await act(() => call("normcore.api.costing.start_costing", { run: sel.value }), __("Đã bắt đầu tính"))) && refresh(),
			lock: async () => (await act(() => call("normcore.api.costing.lock_run", { run: sel.value }), __("Đã khóa lần tính"))) && refresh(),
			verify: async () => {
				const r = await act(() => call("normcore.api.costing.verify_snapshot", { run: sel.value }));
				if (r && typeof r === "object")
					msg.value = r.diff_count
						? __("Ảnh chụp lệch {0} chỗ so với dữ liệu hiện tại.", [r.diff_count])
						: __("Ảnh chụp khớp: {0} dịch vụ, {1} dòng, không có khác biệt.", [r.services, r.lines]);
			},
			dup: async () => {
				const r = await act(() => call("normcore.api.costing.duplicate_run", { run: sel.value }), __("Đã nhân bản"));
				if (r) {
					await reload();
					sel.value = r.name;
				}
			},
			dg, n0, __,
		};
	},
};
</script>
