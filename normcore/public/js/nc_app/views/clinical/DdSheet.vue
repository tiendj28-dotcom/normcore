<template>
	<NcScreen :title="arg ? __('Phiếu bấm giờ') : __('Phiếu bấm giờ')" :sub="sub" :state="state" :error="error" :read-only="readOnly" @retry="reload">
		<section v-if="!arg" class="card" style="flex:1 1 560px">
			<h2>{{ __("Phiếu đã lập") }}</h2>
			<div class="tw">
				<table class="t">
					<thead><tr><th>{{ __("Phiếu") }}</th><th>{{ __("Dịch vụ") }}</th><th>{{ __("Khoa") }}</th><th>{{ __("Ngày") }}</th><th></th></tr></thead>
					<tbody>
						<tr v-for="r in list" :key="r.name"><td><NcName :name="r.service_name" :code="r.name" /></td><td>{{ r.service_name || r.technical_service }}</td><td>{{ r.department_name || r.department }}</td><td>{{ ngay(r.observed_on) }}</td>
							<td><a class="b" :href="'#dd.phieu/' + encodeURIComponent(r.name)">{{ __("Mở") }}</a></td></tr>
						<tr v-if="!list.length"><td colspan="5" class="mut">{{ __("Chưa có phiếu bấm giờ nào.") }}</td></tr>
					</tbody>
				</table>
			</div>
			<form v-if="!readOnly" class="seg" @submit.prevent="create">
				<NcPicker v-model="nw.service" doctype="NC Technical Service" title-field="service_name" :label="__('Dịch vụ')" />
				<NcPicker v-model="nw.department" doctype="NC Department" title-field="department_name" :label="__('Khoa')" />
				<label>{{ __("Ngày") }} <input v-model="nw.on" type="date" /></label>
				<button type="submit" class="b p" :disabled="busy || !nw.service || !nw.department || !nw.on">{{ __("Lập phiếu mới") }}</button>
			</form>
			<p v-if="note" class="note e" role="alert">{{ note }}</p>
		</section>
		<section v-else-if="e" class="card slip" style="flex:1 1 640px">
			<h2>{{ e.doc.technical_service }} · {{ e.doc.department }} · {{ ngay(e.doc.observed_on) }}</h2>
			<p v-if="note" class="note e" role="alert">{{ note }}</p>
			<div v-for="s in e.steps" :key="s.step_id" class="tab">
				<h3>{{ s.step_id }} · {{ s.step_title }} <span class="mut">({{ s.phase }})</span></h3>
				<ul>
					<li v-for="l in linesOf(s)" :key="l.name">{{ l.job_title_label || l.job_title }} · {{ l.headcount }} {{ __("người") }} · {{ n2(l.labor_minutes) }} {{ __("phút") }}</li>
				</ul>
				<form v-if="e.can_write && !readOnly" class="seg" @submit.prevent="addLine(s)">
					<label>{{ __("Chức danh") }}
						<select v-model="row(s).job" :aria-label="__('Chức danh')"><option value="">{{ __("Chọn chức danh") }}</option>
							<option v-for="o in jobOptions(s)" :key="o.value" :value="o.value">{{ o.label }}</option></select></label>
					<label>{{ __("Số người") }} <input v-model.number="row(s).n" type="number" min="1" /></label>
					<span class="clk" role="timer" aria-live="off">{{ mmss(row(s).sec) }}</span>
					<button type="button" class="b" style="min-height:48px" @click="toggle(s)">{{ row(s).run ? __("Dừng") : __("Bấm giờ") }}</button>
					<label>{{ __("Phút đo được") }} <input v-model.number="row(s).min" type="number" step="any" min="0" /></label>
					<button type="submit" class="b p" style="min-height:48px" :disabled="busy || !row(s).job || !(row(s).min > 0)">{{ __("Ghi ca") }}</button>
				</form>
			</div>
		</section>
	</NcScreen>
</template>

<script>
import { computed, onBeforeUnmount, reactive, ref } from "vue";
import NcScreen from "../../components/NcScreen.vue";
import NcPicker from "../../components/NcPicker.vue";
import NcName from "../../components/NcName.vue";
import { call, getDoc, getList, save } from "../../api.js";
import { useLoad, toast } from "../../load.js";
import { n2, ngay } from "../../format.js";
import { __ } from "../../i18n.js";

// dd.phieu (SCR-DSK-015): đồng hồ chạy ở client, chỉ ghi số phút đo được vào NC Time Study (controller kiểm). Không tính tiền.
export default {
	name: "DdSheet",
	components: { NcScreen, NcPicker, NcName },
	props: { arg: { type: String, default: "" }, readOnly: Boolean },
	setup(props) {
		// Danh sách phiếu kèm tên dịch vụ, khoa (tên trước, mã sau).
		async function listWithNames() {
			const rows = await getList("NC Time Study", null, ["name", "technical_service", "department", "observed_on"], { order_by: "observed_on desc" });
			const names = async (doctype, field, codes) => {
				if (!codes.length) return {};
				const found = await getList(doctype, { name: ["in", codes] }, ["name", field]);
				return Object.fromEntries(found.map((x) => [x.name, x[field]]));
			};
			const sv = await names("NC Technical Service", "service_name", [...new Set(rows.map((r) => r.technical_service))]);
			const dp = await names("NC Department", "department_name", [...new Set(rows.map((r) => r.department))]);
			return rows.map((r) => ({ ...r, service_name: sv[r.technical_service], department_name: dp[r.department] }));
		}
		const { state, data, error, reload } = useLoad(() =>
			props.arg
				? call("normcore.api.time_study.get_entry", { name: props.arg })
				: listWithNames()
		);
		const rows = reactive({});
		const busy = ref(false);
		const note = ref("");
		const nw = reactive({ service: "", department: "", on: new Date().toISOString().slice(0, 10) });
		const timers = {};
		const row = (s) => (rows[s.step_id] ||= { job: "", n: 1, sec: 0, run: false, min: null, t0: 0 });
		const toggle = (s) => {
			const r = row(s);
			if (r.run) {
				clearInterval(timers[s.step_id]);
				r.run = false;
				r.min = Math.round((r.sec / 60) * 100) / 100;
			} else {
				r.run = true;
				r.sec = 0;
				r.t0 = Date.now();
				timers[s.step_id] = setInterval(() => (r.sec = Math.floor((Date.now() - r.t0) / 1000)), 500);
			}
		};
		onBeforeUnmount(() => Object.values(timers).forEach(clearInterval));
		async function run(fn, done) {
			busy.value = true;
			note.value = "";
			try {
				await fn();
				if (done) toast(done);
				await reload();
			} catch (e) {
				note.value = e.message;
			} finally {
				busy.value = false;
			}
		}
		return {
			state, error, reload, busy, note, nw, row, toggle,
			e: computed(() => (props.arg ? data.value : null)),
			list: computed(() => (!props.arg && data.value ? data.value : [])),
			sub: computed(() => (props.arg ? __("Bấm giờ từng bước, ghi từng ca.") : __("Chọn phiếu hoặc lập phiếu mới."))),
			jobOptions: (s) => (s.job_title_options && s.job_title_options.length ? s.job_title_options : (data.value && data.value.all_job_titles) || []),
			linesOf: (s) => (data.value ? data.value.lines.filter((l) => l.step_id === s.step_id) : []),
			mmss: (sec) => String(Math.floor(sec / 60)).padStart(2, "0") + ":" + String(sec % 60).padStart(2, "0"),
			addLine: (s) =>
				run(async () => {
					const r = row(s);
					const doc = await getDoc("NC Time Study", props.arg);
					// Phiếu mới đã có sẵn dòng của từng bước và chức danh: ghi vào dòng đó, chưa có mới thêm (server cấm trùng bước + chức danh).
					const cur = doc.lines.find((l) => l.step_id === s.step_id && l.job_title === r.job);
					if (cur) Object.assign(cur, { headcount: r.n || 1, labor_minutes: r.min });
					else doc.lines.push({ doctype: "NC Time Study Line", step_id: s.step_id, job_title: r.job, headcount: r.n || 1, labor_minutes: r.min });
					await save(doc);
					r.sec = 0;
					r.min = null;
				}, __("Đã ghi ca")),
			create: () =>
				run(async () => {
					const proc = await call("normcore.api.procedure.find_existing", { technical_service: nw.service, department: nw.department });
					if (!proc.published) throw new Error(__("Dịch vụ chưa có quy trình đã ban hành tại khoa này."));
					const d = await save({ doctype: "NC Time Study", technical_service: nw.service, department: nw.department, procedure: proc.published, observed_on: nw.on });
					location.hash = "#dd.phieu/" + encodeURIComponent(d.name);
				}),
			n2, ngay, __,
		};
	},
};
</script>
