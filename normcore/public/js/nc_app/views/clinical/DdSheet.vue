<template>
	<NcScreen :title="e && e.doc.service_name ? __('Phiếu bấm giờ · {0}', [e.doc.service_name]) : __('Phiếu bấm giờ')" :sub="sub" :state="state" :error="error" :read-only="readOnly" @retry="reload">
		<section v-if="!id" class="card" style="flex:1 1 560px">
			<h2>{{ __("Phiếu đã lập") }}</h2>
			<div class="tbar">
				<label>{{ __("Tìm") }}<input v-model="lf.q" type="search" :placeholder="__('Tên dịch vụ hoặc mã phiếu')" /></label>
				<label>{{ __("Dịch vụ") }}<select v-model="lf.service"><option value="">{{ __("Tất cả") }}</option><option v-for="x in pickOf('technical_service', 'service_name')" :key="x[0]" :value="x[0]">{{ x[1] }}</option></select></label>
				<label>{{ __("Khoa") }}<select v-model="lf.department"><option value="">{{ __("Tất cả") }}</option><option v-for="x in pickOf('department', 'department_name')" :key="x[0]" :value="x[0]">{{ x[1] }}</option></select></label>
			</div>
			<div class="tw">
				<table class="t">
					<thead><tr><th>{{ __("Dịch vụ") }}</th><th>{{ __("Khoa") }}</th><th>{{ __("Ngày") }}</th><th></th></tr></thead>
					<tbody>
						<tr v-for="r in list.slice(start, start + 50)" :key="r.name"><td><NcName :name="r.service_name" :code="r.name" /></td><td>{{ r.department_name || r.department }}</td><td>{{ ngay(r.observed_on) }}</td>
							<td><a class="b" :href="'#dd.phieu/' + encodeURIComponent(r.name)">{{ __("Mở") }}</a></td></tr>
						<tr v-if="!list.length"><td colspan="4" class="mut">{{ __("Chưa có phiếu bấm giờ nào.") }}</td></tr>
					</tbody>
				</table>
			</div>
			<NcPager :start="start" :total="list.length" @go="start = $event" />
			<h2 v-if="!readOnly">{{ __("Lập phiếu mới") }}</h2>
			<form v-if="!readOnly" class="form-grid" @submit.prevent="create">
				<NcPicker v-model="nw.service" doctype="NC Technical Service" title-field="service_name" :label="__('Dịch vụ')" />
				<NcPicker v-model="nw.department" doctype="NC Department" title-field="department_name" :label="__('Khoa')" />
				<label v-if="nw.versions.length">{{ __("Phiên bản quy trình") }} <select v-model="nw.procedure"><option v-for="p in nw.versions" :key="p.name" :value="p.name">v{{ p.version_no }} · {{ p.name }}</option></select></label>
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
					<div v-if="canWrite" class="seg" role="group" :aria-label="__('Ghi cho')"><button type="button" :aria-pressed="!row(cur).machine ? 'true' : 'false'" @click="setKind(cur, false)">{{ __("Người làm") }}</button><button type="button" :aria-pressed="row(cur).machine ? 'true' : 'false'" @click="setKind(cur, true)">{{ __("Máy") }}</button></div>
					<p v-if="!row(cur).machine && !cur.job_title_options.length"><span class="tag w">{{ __("Chưa khai nhân lực") }}</span> <span class="mut">{{ __("Quy trình chưa ghi chức danh cho bước này; chọn chức danh thật đã làm.") }}</span></p>
					<div v-if="canWrite" class="sp" style="padding:16px;text-align:center">
						<p class="clk" role="timer" aria-live="off">{{ mmss(row(cur).sec) }}</p>
						<button type="button" class="b x" :class="{ p: !row(cur).run }" @click="toggle(cur)">{{ row(cur).run ? __("Dừng") : row(cur).sec ? __("Bấm lại từ đầu") : __("Bắt đầu") }}</button>
					</div>
					<form v-if="canWrite" ref="entry" class="form-grid" @submit.prevent="addLine(cur)" @keydown.enter="byKey">
						<NcPicker v-if="row(cur).machine" v-model="row(cur).eq" doctype="NC Equipment" title-field="equipment_name" :label="__('Thiết bị')" required />
						<label v-if="!row(cur).machine">{{ __("Chức danh") }} *
							<select v-model="row(cur).job"><option value="">{{ __("Chọn chức danh") }}</option><option v-for="o in jobOptions(cur)" :key="o.value" :value="o.value">{{ o.label }}</option></select></label>
						<label v-if="!row(cur).machine">{{ __("Số người") }} <input v-model.number="row(cur).n" type="number" min="1" /></label>
						<label>{{ row(cur).machine ? __("Phút máy chạy") : __("Phút đo được") }} * <input v-model="row(cur).min" type="text" inputmode="decimal" placeholder="0,00" /></label>
						<div class="bs">
							<button type="submit" class="b p" :disabled="busy || !(row(cur).machine ? row(cur).eq : row(cur).job) || !(row(cur).edit ? num(row(cur).min) >= 0 : num(row(cur).min) > 0)">{{ row(cur).edit ? __("Lưu ca đã sửa") : __("Ghi ca") }}</button>
							<span class="mut">{{ __("Enter sang ô kế tiếp; ở ô phút thì ghi ca và sang bước sau.") }}</span>
							<button v-if="row(cur).edit" type="button" class="b" @click="resetRow(cur)">{{ __("Hủy sửa") }}</button>
							<span v-if="overwrites(cur)" class="mut">{{ __("Bước này đã ghi {0} phút cho lựa chọn đó; ghi tiếp sẽ thay số cũ.", [overwrites(cur)]) }}</span>
						</div>
					</form>
					<div class="bs">
						<button type="button" class="b" :disabled="at === 0" @click="leaveTo(at - 1)">{{ __("‹ Bước trước") }}</button>
						<button type="button" class="b" :class="{ p: !canWrite }" :disabled="at >= e.steps.length - 1" @click="leaveTo(at + 1)">{{ __("Bước kế ›") }}</button>
					</div>
				</template>
				<p v-else class="mut">{{ __("Quy trình chưa có bước nào.") }}</p>
			</section>
			<section class="card" style="flex:1 1 320px">
				<h2>{{ __("Các bước") }}</h2>
				<ul class="ql sc" style="max-height:320px">
					<li v-for="(s, i) in e.steps" :key="s.step_id"><button type="button" class="q" :class="{ on: i === at }" :aria-pressed="i === at" @click="leaveTo(i)"><b>{{ s.step_title }}</b><span>{{ s.step_id }} · {{ linesOf(s).length ? __("đã ghi {0} dòng", [linesOf(s).length]) : __("chưa ghi") }}</span></button></li>
				</ul>
			</section>
			<section class="card" style="flex:1 1 100%">
				<h2>{{ __("Các ca đã ghi") }}</h2>
				<div class="tw"><table class="t">
					<thead><tr><th>{{ __("Bước") }}</th><th>{{ __("Chức danh, thiết bị") }}</th><th class="num">{{ __("Số người") }}</th><th class="num">{{ __("Phút") }}</th><th></th></tr></thead>
					<tbody>
						<tr v-for="l in recorded" :key="l.name"><td>{{ l.step.step_title }} <small>{{ l.step.step_id }}</small></td><td>{{ l.job_title_label || l.equipment_label || l.job_title || l.equipment }}</td><td class="num">{{ l.job_title ? n0(l.headcount) : "—" }}</td><td class="num">{{ n2(l.job_title ? l.labor_minutes : l.machine_minutes) }}</td>
							<td><div v-if="canWrite" class="acts"><button type="button" class="b s" :disabled="busy" @click="editLine(l)">{{ __("Sửa") }}</button><button type="button" class="b s" :disabled="busy" @click="removing = l">{{ __("Xóa") }}</button></div></td></tr>
						<tr v-if="!recorded.length"><td colspan="5" class="mut">{{ __("Chưa ghi ca nào.") }}</td></tr>
					</tbody>
				</table></div>
			</section>
			<section class="card" style="flex:1 1 100%">
				<h2>{{ __("Thông tin phiếu") }}</h2>
				<div v-if="canWrite" class="form-grid">
					<label>{{ __("Ngày bấm giờ") }} *<input v-model="head.on" type="date" /></label>
					<NcPicker v-model="head.observer" :fetcher="people" :title="head.name" :label="__('Người bấm giờ')" @picked="head.name = $event.title" />
					<NcPicker v-model="head.procedure" doctype="NC Clinical Procedure" :filters="{ technical_service: e.doc.technical_service, department: e.doc.department, workflow_state: 'Đã ban hành' }" :label="__('Quy trình')" required />
					<div class="bs"><button type="button" class="b" :disabled="busy || !head.on || !head.procedure || !headDirty" @click="saveHead">{{ __("Lưu thông tin phiếu") }}</button></div>
				</div>
				<p v-else>{{ __("Người bấm giờ") }}: <b>{{ e.observer_name || "—" }}</b> · {{ __("Quy trình") }}: {{ e.doc.procedure }}</p>
				<div class="acts"><a class="b s" :href="'#dd.kq/' + pack({ technical_service: e.doc.technical_service, department: e.doc.department, procedure: e.doc.procedure })">{{ __("Xem kết quả bấm giờ") }}</a>
					<a v-if="!readOnly" class="b s" :href="'#dd.phieu/+' + pack({ technical_service: e.doc.technical_service, department: e.doc.department })">{{ __("Lập phiếu mới cho dịch vụ này") }}</a></div>
			</section>
			<NcActivity :key="'a' + saved" doctype="NC Time Study" :name="e.doc.name" />
		</template>
		<NcConfirm v-if="going" :title="__('Dừng và ghi ca này?')" :ok-label="__('Dừng và ghi ca')" :cancel-label="__('Ở lại, đồng hồ chạy tiếp')" :identity="{ name: cur.step_title, code: cur.step_id }" :consequence="__('Đồng hồ của bước này đang chạy. Dừng thì số phút đo được ghi vào phiếu rồi sang bước đã chọn.')" :valid="!lackOf(cur)" :busy="busy" :error="note" @close="going = null" @ok="stopAndGo">
			<p v-if="lackOf(cur)" class="note w">{{ __("Chưa ghi được: {0}. Bấm Ở lại để chọn, hoặc bỏ số đo.", [lackOf(cur)]) }}</p>
			<button type="button" class="b" :disabled="busy" @click="dropAndGo">{{ __("Bỏ số đo, sang bước khác") }}</button>
		</NcConfirm>
		<NcConfirm v-if="removing" :title="__('Xóa dòng bấm giờ')" :ok-label="__('Xóa')" :identity="{ name: removing.step.step_title, code: removing.job_title_label || removing.equipment_label }" :consequence="__('Số phút của dòng này bị bỏ khỏi phiếu.')" :busy="busy" @close="removing = null" @ok="removeLine" />
	</NcScreen>
</template>

<script>
import { computed, nextTick, onBeforeUnmount, reactive, ref, watch } from "vue";
import NcScreen from "../../components/NcScreen.vue";
import NcPicker from "../../components/NcPicker.vue";
import NcPager from "../../components/NcPager.vue";
import NcConfirm from "../../components/NcConfirm.vue";
import NcActivity from "../../components/NcActivity.vue";
import { packArg, readArg } from "./clinical.js";
import NcName from "../../components/NcName.vue";
import { call, getDoc, getList, save } from "../../api.js";
import { useLoad, toast } from "../../load.js";
import { enterNext, focusField } from "../../enter.js";
import { n0, n2, ngay, num } from "../../format.js";
import { withNames } from "../../names.js";
import { __ } from "../../i18n.js";

// dd.phieu (SCR-DSK-015): đồng hồ chạy ở client, chỉ ghi số phút đo được vào NC Time Study (controller kiểm). Không tính tiền.
export default {
	name: "DdSheet",
	components: { NcScreen, NcPicker, NcPager, NcConfirm, NcActivity, NcName },
	props: { arg: { type: String, default: "" }, readOnly: Boolean },
	setup(props) {
		// Địa chỉ: #dd.phieu/<phiếu> · #dd.phieu/+technical_service=…&department=… (lập phiếu mới điền sẵn).
		const id = props.arg.startsWith("+") ? "" : props.arg;
		const preset = id ? {} : readArg(props.arg.slice(1));
		// Phiếu và danh sách kèm tên dịch vụ, khoa (tên trước, mã sau).
		const named = async (list) => (await withNames(list, ["technical_service", "department"])).map((r) => ({ ...r, service_name: r.technical_service_label, department_name: r.department_label }));
		const { state, data, error, reload, refresh } = useLoad(async () => {
			if (!id) return named(await getList("NC Time Study", null, ["name", "technical_service", "department", "observed_on"], { order_by: "observed_on desc", limit_page_length: 0 }));
			const entry = await call("normcore.api.time_study.get_entry", { name: id });
			entry.doc = (await named([entry.doc]))[0];
			Object.assign(head, { on: entry.doc.observed_on || "", observer: entry.doc.observer || "", name: entry.observer_name || "", procedure: entry.doc.procedure || "" });
			return entry;
		});
		const head = reactive({ on: "", observer: "", name: "", procedure: "" });
		const saved = ref(0);
		const removing = ref(null);
		const lf = reactive({ q: "", service: "", department: "" });
		const start = ref(0);
		watch(lf, () => (start.value = 0));
		const at = ref(0);
		const rows = reactive({});
		const busy = ref(false);
		const note = ref("");
		const nw = reactive({ service: preset.technical_service || "", department: preset.department || "", procedure: "", versions: [], on: new Date().toISOString().slice(0, 10) });
		// Quy trình đã ban hành của dịch vụ tại khoa, bản mới nhất chọn sẵn.
		watch(
			() => [nw.service, nw.department],
			async ([service, department]) => {
				nw.versions = [];
				nw.procedure = "";
				if (!service || !department) return;
				const found = await getList("NC Clinical Procedure", { technical_service: service, department, workflow_state: "Đã ban hành" }, ["name", "version_no"], { order_by: "version_no desc" }).catch(() => []);
				if (nw.service !== service || nw.department !== department) return;
				nw.versions = found;
				nw.procedure = found.length ? found[0].name : "";
			},
			{ immediate: true }
		);
		const timers = {};
		// Chức danh của bước điền sẵn khi quy trình chỉ khai một chức danh (G15).
		const blank = (s) => ({ job: s.job_title_options.length === 1 ? s.job_title_options[0].value : "", machine: false, eq: "", n: 1, sec: 0, run: false, min: "", t0: 0, edit: false });
		const row = (s) => (rows[s.step_id] ||= blank(s));
		const resetRow = (s) => {
			clearInterval(timers[s.step_id]);
			rows[s.step_id] = blank(s);
		};
		// Ghi bằng Enter thì sang luôn bước sau, con trỏ vào ô đầu còn trống; bấm nút thì đứng yên.
		const entry = ref(null);
		let keyed = false;
		const byKey = (e) => {
			keyed = true;
			enterNext(e);
			keyed = false;
		};
		async function toNextStep() {
			if (at.value < data.value.steps.length - 1) at.value++;
			await nextTick();
			const all = entry.value ? [...entry.value.querySelectorAll("input, select")] : [];
			focusField(all.find((x) => !x.value) || all[0]);
		}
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
		// Đồng hồ đang chạy thì hỏi trước khi sang bước khác (N8).
		const going = ref(null); // { to, then }: bước định sang, việc làm sau khi sang
		const now = () => data.value.steps[at.value];
		const arrive = ({ to, then }) => {
			going.value = null;
			at.value = to;
			if (then) then();
		};
		function leaveTo(to, then) {
			if (!canWrite.value || !row(now()).run) return arrive({ to, then });
			note.value = "";
			going.value = { to, then };
		}
		const lackOf = (s) => (row(s).machine ? (row(s).eq ? "" : __("chưa chọn thiết bị")) : row(s).job ? "" : __("chưa chọn chức danh"));
		async function stopAndGo() {
			const s = now();
			if (row(s).run) toggle(s);
			if (!(num(row(s).min) > 0)) return void (note.value = __("Đồng hồ chưa đo được phút nào."));
			if (await addLine(s)) arrive(going.value);
		}
		function dropAndGo() {
			resetRow(now());
			arrive(going.value);
		}
		const canWrite = computed(() => !!(id && data.value && data.value.can_write && !props.readOnly));
		async function run(fn, done) {
			busy.value = true;
			note.value = "";
			try {
				await fn();
				if (done) toast(done);
				saved.value++;
				await refresh();
				return true;
			} catch (e) {
				note.value = e.message;
			} finally {
				busy.value = false;
			}
		}
		const addLine = (s) =>
			run(async () => {
				const r = row(s);
				const doc = await getDoc("NC Time Study", id);
				// Phiếu mới đã có sẵn dòng của từng bước và chức danh: ghi vào dòng đó, chưa có mới thêm (server cấm trùng bước + chức danh).
				const cur = doc.lines.find((l) => l.step_id === s.step_id && (r.machine ? l.equipment === r.eq : l.job_title === r.job));
				const values = r.machine ? { machine_minutes: num(r.min) } : { headcount: r.n || 1, labor_minutes: num(r.min) };
				if (cur) Object.assign(cur, values);
				else doc.lines.push({ doctype: "NC Time Study Line", step_id: s.step_id, ...(r.machine ? { equipment: r.eq } : { job_title: r.job }), ...values });
				await save(doc);
				resetRow(s);
			}, __("Đã ghi ca: {0} · {1}", [s.step_title, id]));
		return {
			state, error, reload, busy, note, nw, row, toggle, id, head, saved, removing, lf, start, pack: packArg,
			e: computed(() => (id ? data.value : null)),
			list: computed(() => {
				const t = lf.q.trim().toLowerCase();
				return (!id && data.value ? data.value : []).filter((r) => (!lf.service || r.technical_service === lf.service) && (!lf.department || r.department === lf.department) && (!t || (r.name + " " + r.technical_service + " " + r.service_name).toLowerCase().includes(t)));
			}),
			pickOf: (key, label) => [...new Map((!id && data.value ? data.value : []).map((r) => [r[key], r[label] || r[key]])).entries()],
			headDirty: computed(() => !!(id && data.value) && (head.on !== (data.value.doc.observed_on || "") || head.observer !== (data.value.doc.observer || "") || head.procedure !== data.value.doc.procedure)),
			people: async (txt) => (await call("normcore.api.nc_data.search_people", { doctype: "NC Time Study", name: id, txt })).map((u) => ({ name: u.name, title: u.full_name })),
			saveHead: () => run(async () => save(Object.assign(await getDoc("NC Time Study", id), { observed_on: head.on, observer: head.observer || null, procedure: head.procedure })), __("Đã lưu thông tin phiếu {0}", [id])),
			// Máy của bước điền sẵn khi quy trình chỉ khai một máy.
			setKind: (s, machine) => {
				const r = row(s);
				r.machine = machine;
				if (machine && !r.eq && s.equipment_options.length === 1) r.eq = s.equipment_options[0].value;
			},
			removeLine: async () => {
				const l = removing.value;
				await run(async () => {
					const doc = await getDoc("NC Time Study", id);
					doc.lines = doc.lines.filter((x) => x.name !== l.name);
					await save(doc);
				}, __("Đã xóa dòng bấm giờ của bước {0}", [l.step.step_title]));
				removing.value = null;
			},
			sub: computed(() => (id && data.value ? [data.value.doc.name, data.value.doc.department_name, ngay(data.value.doc.observed_on)].filter(Boolean).join(" · ") : __("Chọn phiếu hoặc lập phiếu mới."))),
			jobOptions: (s) => (s.job_title_options && s.job_title_options.length ? s.job_title_options : (data.value && data.value.all_job_titles) || []),
			at, num, resetRow, linesOf,
			cur: computed(() => (id && data.value ? data.value.steps[at.value] || null : null)),
			canWrite, going, leaveTo, lackOf, stopAndGo, dropAndGo,
			recorded: computed(() => (id && data.value ? data.value.steps.flatMap((s) => linesOf(s).map((l) => ({ ...l, step: s }))) : [])),
			overwrites: (s) => {
				const r = row(s);
				const l = linesOf(s).find((x) => (r.machine ? x.equipment && x.equipment === r.eq : x.job_title && x.job_title === r.job));
				return l && !r.edit ? n2(r.machine ? l.machine_minutes : l.labor_minutes) : "";
			},
			editLine: (l) =>
				leaveTo(data.value.steps.findIndex((s) => s.step_id === l.step_id), () => {
					resetRow(l.step);
					Object.assign(row(l.step), { machine: !l.job_title, eq: l.equipment || "", job: l.job_title || "", n: l.headcount || 1, min: String(l.job_title ? l.labor_minutes : l.machine_minutes).replace(".", ","), edit: true });
					window.scrollTo(0, 0);
				}),
			entry, byKey,
			mmss: (sec) => String(Math.floor(sec / 60)).padStart(2, "0") + ":" + String(sec % 60).padStart(2, "0"),
			addLine: async (s) => {
				const go = keyed && !row(s).edit;
				const ok = await addLine(s);
				if (ok && go) await toNextStep();
			},
			create: () =>
				run(async () => {
					const proc = nw.procedure || (await call("normcore.api.procedure.find_existing", { technical_service: nw.service, department: nw.department })).published;
					if (!proc) throw new Error(__("Dịch vụ chưa có quy trình đã ban hành tại khoa này."));
					const d = await save({ doctype: "NC Time Study", technical_service: nw.service, department: nw.department, procedure: proc, observed_on: nw.on });
					location.hash = "#dd.phieu/" + encodeURIComponent(d.name);
				}),
			n0, n2, ngay, __,
		};
	},
};
</script>
