<template>
	<NcScreen :title="e && e.doc.service_name ? __('Phiếu bấm giờ · {0}', [e.doc.service_name]) : __('Phiếu bấm giờ')" :sub="sub" :state="state" :error="error" :read-only="readOnly" @retry="reload">
		<section v-if="!arg" class="card" style="flex:1 1 560px">
			<h2>{{ __("Phiếu đã lập") }}</h2>
			<div class="tw">
				<table class="t">
					<thead><tr><th>{{ __("Dịch vụ") }}</th><th>{{ __("Khoa") }}</th><th>{{ __("Ngày") }}</th><th></th></tr></thead>
					<tbody>
						<tr v-for="r in list" :key="r.name"><td><NcName :name="r.service_name" :code="r.name" /></td><td>{{ r.department_name || r.department }}</td><td>{{ ngay(r.observed_on) }}</td>
							<td><a class="b" :href="'#dd.phieu/' + encodeURIComponent(r.name)">{{ __("Mở") }}</a></td></tr>
						<tr v-if="!list.length"><td colspan="4" class="mut">{{ __("Chưa có phiếu bấm giờ nào.") }}</td></tr>
					</tbody>
				</table>
			</div>
			<h2 v-if="!readOnly">{{ __("Lập phiếu mới") }}</h2>
			<form v-if="!readOnly" class="form-grid" @submit.prevent="create">
				<NcPicker v-model="nw.service" doctype="NC Technical Service" title-field="service_name" :label="__('Dịch vụ')" />
				<NcPicker v-model="nw.department" doctype="NC Department" title-field="department_name" :label="__('Khoa')" />
				<label>{{ __("Ngày") }} <input v-model="nw.on" type="date" /></label>
				<div class="bs"><button type="submit" class="b p" :disabled="busy || !nw.service || !nw.department || !nw.on">{{ __("Lập phiếu mới") }}</button></div>
			</form>
			<p v-if="note" class="note e" role="alert">{{ note }}</p>
		</section>
		<template v-else-if="e">
			<section class="card tab" style="flex:2 1 560px">
				<p v-if="note" class="note e pre" role="alert">{{ note }}</p>
				<template v-if="cur">
					<p class="mut">{{ __("Bước {0} trên {1}", [at + 1, e.steps.length]) }} · {{ cur.phase }}</p>
					<h2>{{ cur.step_title }} <small class="mut">{{ cur.step_id }}</small></h2>
					<p v-if="!cur.job_title_options.length"><span class="tag w">{{ __("Chưa khai nhân lực") }}</span> <span class="mut">{{ __("Quy trình chưa ghi chức danh cho bước này; chọn chức danh thật đã làm.") }}</span></p>
					<div v-if="canWrite" class="sp" style="padding:16px;text-align:center">
						<p class="clk" role="timer" aria-live="off">{{ mmss(row(cur).sec) }}</p>
						<button type="button" class="b x" :class="{ p: !row(cur).run }" @click="toggle(cur)">{{ row(cur).run ? __("Dừng") : row(cur).sec ? __("Bấm lại từ đầu") : __("Bắt đầu") }}</button>
					</div>
					<form v-if="canWrite" class="form-grid" @submit.prevent="addLine(cur)">
						<label>{{ __("Chức danh") }} *
							<select v-model="row(cur).job"><option value="">{{ __("Chọn chức danh") }}</option><option v-for="o in jobOptions(cur)" :key="o.value" :value="o.value">{{ o.label }}</option></select></label>
						<label>{{ __("Số người") }} <input v-model.number="row(cur).n" type="number" min="1" /></label>
						<label>{{ __("Phút đo được") }} * <input v-model="row(cur).min" type="text" inputmode="decimal" placeholder="0,00" /></label>
						<div class="bs">
							<button type="submit" class="b p" :disabled="busy || !row(cur).job || !(num(row(cur).min) > 0)">{{ row(cur).edit ? __("Lưu ca đã sửa") : __("Ghi ca") }}</button>
							<button v-if="row(cur).edit" type="button" class="b" @click="resetRow(cur)">{{ __("Hủy sửa") }}</button>
							<span v-if="overwrites(cur)" class="mut">{{ __("Bước này đã ghi chức danh đó {0} phút; ghi tiếp sẽ thay số cũ.", [overwrites(cur)]) }}</span>
						</div>
					</form>
					<div class="bs">
						<button type="button" class="b" :disabled="at === 0" @click="at--">{{ __("‹ Bước trước") }}</button>
						<button type="button" class="b" :class="{ p: !canWrite }" :disabled="at >= e.steps.length - 1" @click="at++">{{ __("Bước kế ›") }}</button>
					</div>
				</template>
				<p v-else class="mut">{{ __("Quy trình chưa có bước nào.") }}</p>
			</section>
			<section class="card" style="flex:1 1 320px">
				<h2>{{ __("Các bước") }}</h2>
				<ul class="ql sc" style="max-height:320px">
					<li v-for="(s, i) in e.steps" :key="s.step_id"><button type="button" class="q" :class="{ on: i === at }" :aria-pressed="i === at" @click="at = i"><b>{{ s.step_title }}</b><span>{{ s.step_id }} · {{ linesOf(s).length ? __("đã ghi {0} chức danh", [linesOf(s).length]) : __("chưa ghi") }}</span></button></li>
				</ul>
			</section>
			<section class="card" style="flex:1 1 100%">
				<h2>{{ __("Các ca đã ghi") }}</h2>
				<div class="tw"><table class="t">
					<thead><tr><th>{{ __("Bước") }}</th><th>{{ __("Chức danh") }}</th><th class="num">{{ __("Số người") }}</th><th class="num">{{ __("Phút") }}</th><th></th></tr></thead>
					<tbody>
						<tr v-for="l in recorded" :key="l.name"><td>{{ l.step.step_title }} <small>{{ l.step.step_id }}</small></td><td>{{ l.job_title_label || l.equipment_label || l.job_title || l.equipment }}</td><td class="num">{{ l.job_title ? n0(l.headcount) : "—" }}</td><td class="num">{{ n2(l.job_title ? l.labor_minutes : l.machine_minutes) }}</td>
							<td><button v-if="canWrite && l.job_title" type="button" class="b s" @click="editLine(l)">{{ __("Sửa") }}</button></td></tr>
						<tr v-if="!recorded.length"><td colspan="5" class="mut">{{ __("Chưa ghi ca nào.") }}</td></tr>
					</tbody>
				</table></div>
			</section>
		</template>
	</NcScreen>
</template>

<script>
import { computed, onBeforeUnmount, reactive, ref } from "vue";
import NcScreen from "../../components/NcScreen.vue";
import NcPicker from "../../components/NcPicker.vue";
import NcName from "../../components/NcName.vue";
import { call, getDoc, getList, save } from "../../api.js";
import { useLoad, toast } from "../../load.js";
import { n0, n2, ngay, num } from "../../format.js";
import { withNames } from "../../names.js";
import { __ } from "../../i18n.js";

// dd.phieu (SCR-DSK-015): đồng hồ chạy ở client, chỉ ghi số phút đo được vào NC Time Study (controller kiểm). Không tính tiền.
export default {
	name: "DdSheet",
	components: { NcScreen, NcPicker, NcName },
	props: { arg: { type: String, default: "" }, readOnly: Boolean },
	setup(props) {
		// Phiếu và danh sách kèm tên dịch vụ, khoa (tên trước, mã sau).
		const named = async (list) => (await withNames(list, ["technical_service", "department"])).map((r) => ({ ...r, service_name: r.technical_service_label, department_name: r.department_label }));
		const { state, data, error, reload, refresh } = useLoad(async () => {
			if (!props.arg) return named(await getList("NC Time Study", null, ["name", "technical_service", "department", "observed_on"], { order_by: "observed_on desc" }));
			const entry = await call("normcore.api.time_study.get_entry", { name: props.arg });
			entry.doc = (await named([entry.doc]))[0];
			return entry;
		});
		const at = ref(0);
		const rows = reactive({});
		const busy = ref(false);
		const note = ref("");
		const nw = reactive({ service: "", department: "", on: new Date().toISOString().slice(0, 10) });
		const timers = {};
		// Chức danh của bước điền sẵn khi quy trình chỉ khai một chức danh (G15).
		const blank = (s) => ({ job: s.job_title_options.length === 1 ? s.job_title_options[0].value : "", n: 1, sec: 0, run: false, min: "", t0: 0, edit: false });
		const row = (s) => (rows[s.step_id] ||= blank(s));
		const resetRow = (s) => {
			clearInterval(timers[s.step_id]);
			rows[s.step_id] = blank(s);
		};
		const linesOf = (s) => (data.value && data.value.lines ? data.value.lines.filter((l) => l.step_id === s.step_id && (l.labor_minutes > 0 || l.machine_minutes > 0)) : []);
		const toggle = (s) => {
			const r = row(s);
			if (r.run) {
				clearInterval(timers[s.step_id]);
				r.run = false;
				r.min = String(Math.round((r.sec / 60) * 100) / 100).replace(".", ",");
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
				await refresh();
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
			sub: computed(() => (props.arg && data.value ? [data.value.doc.name, data.value.doc.department_name, ngay(data.value.doc.observed_on)].filter(Boolean).join(" · ") : __("Chọn phiếu hoặc lập phiếu mới."))),
			jobOptions: (s) => (s.job_title_options && s.job_title_options.length ? s.job_title_options : (data.value && data.value.all_job_titles) || []),
			at, num, resetRow, linesOf,
			cur: computed(() => (props.arg && data.value ? data.value.steps[at.value] || null : null)),
			canWrite: computed(() => !!(props.arg && data.value && data.value.can_write && !props.readOnly)),
			recorded: computed(() => (props.arg && data.value ? data.value.steps.flatMap((s) => linesOf(s).map((l) => ({ ...l, step: s }))) : [])),
			overwrites: (s) => {
				const l = linesOf(s).find((x) => x.job_title === row(s).job);
				return l && l.labor_minutes > 0 && !row(s).edit ? n2(l.labor_minutes) : "";
			},
			editLine: (l) => {
				at.value = data.value.steps.findIndex((s) => s.step_id === l.step_id);
				resetRow(l.step);
				Object.assign(row(l.step), { job: l.job_title, n: l.headcount || 1, min: String(l.labor_minutes).replace(".", ","), edit: true });
				window.scrollTo(0, 0);
			},
			mmss: (sec) => String(Math.floor(sec / 60)).padStart(2, "0") + ":" + String(sec % 60).padStart(2, "0"),
			addLine: (s) =>
				run(async () => {
					const r = row(s);
					const doc = await getDoc("NC Time Study", props.arg);
					// Phiếu mới đã có sẵn dòng của từng bước và chức danh: ghi vào dòng đó, chưa có mới thêm (server cấm trùng bước + chức danh).
					const cur = doc.lines.find((l) => l.step_id === s.step_id && l.job_title === r.job);
					if (cur) Object.assign(cur, { headcount: r.n || 1, labor_minutes: num(r.min) });
					else doc.lines.push({ doctype: "NC Time Study Line", step_id: s.step_id, job_title: r.job, headcount: r.n || 1, labor_minutes: num(r.min) });
					await save(doc);
					resetRow(s);
				}, __("Đã ghi ca: {0} · {1}", [s.step_title, props.arg])),
			create: () =>
				run(async () => {
					const proc = await call("normcore.api.procedure.find_existing", { technical_service: nw.service, department: nw.department });
					if (!proc.published) throw new Error(__("Dịch vụ chưa có quy trình đã ban hành tại khoa này."));
					const d = await save({ doctype: "NC Time Study", technical_service: nw.service, department: nw.department, procedure: proc.published, observed_on: nw.on });
					location.hash = "#dd.phieu/" + encodeURIComponent(d.name);
				}),
			n0, n2, ngay, __,
		};
	},
};
</script>
