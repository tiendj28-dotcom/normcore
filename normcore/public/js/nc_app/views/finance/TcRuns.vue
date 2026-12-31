<template>
	<NcForm v-if="editing" :key="arg" doctype="NC Costing Run" :name="record" :label="__('lần tính giá')" :back="record ? link(record) : '#tc.tg.kq'" :open="link" :intro="__('Bỏ trống phạm vi khoa và dịch vụ thì tính mọi dịch vụ đủ điều kiện. Lưu xong bấm Chạy tính giá ở màn danh sách.')" :frozen-text="__('Lần tính đã chạy nên không sửa đầu vào được. Nhân bản để tính với đầu vào khác.')" :after="RunSuggest" :notes="RunSuggest.notes" :read-only="readOnly" />
	<NcScreen v-else :title="__('Các lần tính giá')" :sub="__('Chạy, khóa và xem kết quả từng lần tính.')" :state="state" :error="error" :read-only="readOnly" @retry="reload">
		<section class="card" style="flex:1 1 320px;max-width:420px">
			<h2>{{ __("Lần tính") }}</h2>
			<div v-if="canAdd" class="bs"><a class="b p" href="#tc.tg.kq/+">{{ __("Tạo lần tính giá") }}</a></div>
			<label>{{ __("Tìm") }}<input v-model="q" type="search" :placeholder="__('Tên, mã hoặc trạng thái')" /></label>
			<ul class="ql sc">
				<li v-for="r in shown" :key="r.name">
					<a class="q" :class="{ on: arg === r.name }" :aria-current="arg === r.name ? 'true' : null" :href="'#tc.tg.kq/' + encodeURIComponent(r.name)">
						<b>{{ r.title || r.name }}</b><span>{{ r.name }} · {{ ngay(r.creation) }} · {{ r.owner_label || r.owner }}</span><span class="tag" :class="tone(r.status)">{{ r.status }}{{ r.status === "Đang tính" ? " · " + n0(r.progress) + "%" : "" }}</span><span v-if="r.based_on_run" class="tag">{{ __("Kịch bản") }}</span>
					</a>
				</li>
			</ul>
			<p v-if="!shown.length" class="mut">{{ __("Không có lần tính giá nào.") }}</p>
		</section>
		<section class="card" style="flex:2 1 620px">
			<template v-if="cur">
				<h2><NcName :name="cur.title" :code="cur.name" /> <span class="tag" :class="tone(cur.status)">{{ cur.status }}</span> <span v-if="cur.based_on_run" class="tag">{{ __("Kịch bản") }}</span></h2>
				<p class="mut">{{ __("Tạo ngày {0} bởi {1}", [ngay(cur.creation), cur.owner_label || cur.owner]) }}</p>
				<div v-if="cur.based_on_run" class="note"><strong>{{ __("Kịch bản điều chỉnh") }}</strong> {{ __("Lập từ lần tính") }} <a :href="link(cur.based_on_run)">{{ cur.based_on_run }}</a>. {{ __("Kịch bản được tính lại ở Bàn so sánh giá, không chạy, khóa, sửa hay nhân bản ở đây.") }} <a :href="'#tc.gia.ss/' + encodeURIComponent(cur.based_on_run)">{{ __("Mở Bàn so sánh giá của lần gốc") }}</a></div>
				<div v-if="canAct" class="acts">
					<button v-if="RUNNABLE.includes(cur.status)" type="button" class="b" :class="{ p: cur.status !== 'Đã tính' }" :disabled="busy" @click="askStart">{{ cur.status === "Đã tính" ? __("Tính lại") : __("Chạy tính giá") }}</button>
					<button v-if="cur.status === 'Đã tính'" type="button" class="b p" :disabled="busy || !detail || !!blocked" :title="blocked ? __('Còn dòng đối soát chưa giải trình') : null" @click="askLock">{{ __("Khóa lần tính") }}</button>
					<button v-if="detail && detail.can_duplicate" type="button" class="b" :disabled="busy || cur.status === 'Đang tính'" @click="askDup">{{ __("Nhân bản") }}</button>
					<button v-if="!['Đang tính', 'Đã khóa'].includes(cur.status)" type="button" class="b" :disabled="busy" @click="askName">{{ __("Đổi tên") }}</button>
					<a v-if="cur.status === 'Nháp' || cur.status === 'Tính lỗi'" class="b" :href="'#tc.tg.kq/sua:' + encodeURIComponent(cur.name)">{{ __("Sửa đầu vào") }}</a>
				</div>
				<div class="acts">
					<button v-if="detail && detail.can_verify" type="button" class="b s" :disabled="busy" @click="verify">{{ __("Kiểm tra số liệu đã khóa") }}</button>
					<a v-if="!DONE.includes(cur.status)" class="b s" :href="'#tc.tg.thieu/' + encodeURIComponent(cur.name)">{{ __("Dữ liệu còn thiếu") }}</a>
					<template v-if="DONE.includes(cur.status) && !cur.based_on_run">
						<a class="b s" :href="'#tc.ds.cp/' + encodeURIComponent(cur.name)">{{ __("Đối soát chi phí") }}</a>
						<a class="b s" :href="'#tc.ds.vc/' + encodeURIComponent(cur.name)">{{ __("Đối soát vật chất") }}</a>
						<a class="b s" :href="'#tc.gia.ss/' + encodeURIComponent(cur.name)">{{ __("So sánh giá") }}</a>
					</template>
					<a v-if="cur.status === 'Đã khóa' && canOpen('tc.gia.xh')" class="b s" :href="'#tc.gia.xh/' + encodeURIComponent(cur.name)">{{ __("Xuất hồ sơ") }}</a>
					<a v-if="cur.status === 'Đã khóa' && !readOnly" class="b s" :href="'#tc.gia.pa/+' + encodeURIComponent(cur.name)">{{ __("Lập phương án giá") }}</a>
				</div>
				<div v-if="note" class="note e" role="alert"><span class="pre">{{ note }}</span> <a v-if="needsSettings(note)" class="b s" href="#qt.ts/sua">{{ __("Mở Tham số vận hành") }}</a></div>
				<p v-if="msg" class="note" :class="{ w: diffs.length }" role="status">{{ msg }}</p>
				<ul v-if="diffs.length" class="note w"><li v-for="(x, i) in diffs" :key="i">{{ x }}</li></ul>
				<p v-if="cur.status === 'Tính lỗi'" class="note e">{{ __("Lần tính bị lỗi giữa chừng, chưa có kết quả dùng được. Xem Dữ liệu còn thiếu, sửa đầu vào rồi chạy lại; nếu vẫn lỗi, nhờ quản trị xem nhật ký lỗi.") }}</p>
				<p v-else-if="cur.status === 'Đang tính'" class="note" role="status">{{ __("Đang tính {0}%. Màn hình tự cập nhật, bạn có thể rời đi rồi quay lại.", [n0(cur.progress)]) }}</p>
				<p v-else-if="cur.status === 'Đã khóa'" class="mut">{{ __("Số liệu đã khóa, không sửa và không tính lại được. Muốn đổi đầu vào thì nhân bản thành lần tính mới.") }}</p>
				<div v-if="blocked" class="note w">{{ __("Chưa khóa được: {0} dòng đối soát chưa có giải trình.", [blocked]) }}<template v-if="detail.physical_unreconciled"> {{ __("Trong đó {0} khoa chưa có số xuất kho để đối soát vật chất.", [detail.physical_unreconciled]) }}</template> <a :href="'#tc.ds.cp/' + encodeURIComponent(cur.name)">{{ __("Mở đối soát chi phí") }}</a> · <a :href="'#tc.ds.vc/' + encodeURIComponent(cur.name)">{{ __("Mở đối soát vật chất") }}</a></div>
				<ul v-if="info && info.run_warnings.length" class="note w"><li v-for="(w, i) in info.run_warnings" :key="i">{{ w }}</li></ul>
				<p v-if="results.length && !results.some((r) => r.has_allocation)" class="note w">{{ __("Kết quả chưa gồm chi phí phân bổ chung. Kiểm tra số liệu kế toán và quy tắc phân bổ của lần tính.") }}</p>
				<RunInfo :key="cur.name" :name="cur.name" :stamp="cur.modified" :open="!DONE.includes(cur.status)" />
				<div v-if="scenarios.length" class="note"><strong>{{ __("Kịch bản ({0})", [scenarios.length]) }}</strong><ul><li v-for="x in scenarios" :key="x.name"><a :href="link(x.name)">{{ x.title || x.name }}</a> · {{ x.status }}</li></ul></div>
				<p v-if="results.length" class="acts"><button v-for="g in groups" :key="g.key" type="button" class="tag" :class="g.tone" :aria-pressed="only === g.key ? 'true' : 'false'" @click="only = only === g.key ? '' : g.key">{{ g.label }}: {{ g.count }}</button><button v-if="only" type="button" class="b s" @click="only = ''">{{ __("Hiện tất cả") }}</button></p>
				<div class="tw">
					<table class="t">
						<thead><tr><th>{{ __("Dịch vụ") }}</th><th>{{ __("Khoa") }}</th><th>{{ __("Tình trạng") }}</th><th class="num">{{ __("Giá thành đầy đủ") }}</th><th class="num">{{ __("Giá tính") }}</th><th class="num">{{ __("Giá làm tròn") }}</th><th></th></tr></thead>
						<tbody>
							<template v-for="r in results.filter((x) => !only || kindOf(x) === only)" :key="r.name">
								<tr>
									<td><NcName :name="r.service_name" :code="r.service" /><span v-if="r.is_paraclinical" class="tag">{{ __("Cận lâm sàng") }}</span><button v-if="r.has_volume_warning" type="button" class="tag w" @click="toggle(r)">{{ __("Sản lượng 0") }}</button></td><td>{{ r.department_name || r.department }}</td>
									<td><button type="button" class="tag" :class="TONE[kindOf(r)]" :aria-expanded="opened === r.name ? 'true' : 'false'" @click="toggle(r)">{{ kindOf(r) === "warn" ? __("Cảnh báo ({0})", [r.warnings.length]) : __(KIND[kindOf(r)]) }}</button></td>
									<td class="num">{{ dg(r.full_cost) }}</td><td class="num">{{ dg(r.calculated_price) }}</td><td class="num">{{ dg(r.rounded_price) }}</td>
									<td><div class="acts"><a class="b s" :href="'#tc.tg.gt/' + encodeURIComponent(r.name)">{{ __("Giải trình") }}</a><button v-if="r.test_systems.length" type="button" class="b s" :aria-expanded="sysOf === r.name ? 'true' : 'false'" @click="sysOf = sysOf === r.name ? '' : r.name">{{ __("Hệ thống ({0})", [r.test_systems.length]) }}</button></div></td>
								</tr>
								<tr v-if="opened === r.name"><td colspan="7"><ul v-if="r.warnings.length" class="note" :class="TONE[kindOf(r)]"><li v-for="(w, i) in r.warnings" :key="i">{{ w }}</li></ul><p v-else class="note">{{ __("Dịch vụ này tính xong, không có cảnh báo.") }}</p></td></tr>
								<tr v-if="sysOf === r.name"><td colspan="7"><table class="t">
									<thead><tr><th>{{ __("Hệ thống xét nghiệm") }}</th><th>{{ __("Bộ định mức") }}</th><th class="num">{{ __("Kết quả người bệnh") }}</th><th class="num">{{ __("Tỷ lệ") }}</th><th class="num">{{ __("Hệ số k") }}</th><th class="num">{{ __("Chi phí trực tiếp") }}</th></tr></thead>
									<tbody><tr v-for="x in r.test_systems" :key="x.test_system"><td>{{ x.test_system }} <span v-if="x.low_volume_warning" class="tag w">{{ __("Sản lượng thấp") }}</span></td><td><a v-if="x.norm_set" :href="'#du-lieu/' + encodeURIComponent('NC Norm Set') + '/' + encodeURIComponent(x.norm_set)">{{ x.norm_set }}</a></td><td class="num">{{ n0(x.patient_results) }}</td><td class="num">{{ pc(x.share_pct) }}</td><td class="num">{{ nk(x.k_factor) }} <span v-if="x.k_estimated" class="tag">{{ __("ước tính") }}</span></td><td class="num">{{ dg(x.direct_cost) }}</td></tr></tbody>
								</table><p v-if="r.eqa_cost">{{ __("Ngoại kiểm: {0}", [dg(r.eqa_cost)]) }}</p></td></tr>
							</template>
							<tr v-if="!results.length"><td colspan="7" class="mut">{{ detail ? __("Lần tính này chưa có kết quả.") : __("Đang tải…") }}</td></tr>
						</tbody>
					</table>
				</div>
				<RunDiff v-if="DONE.includes(cur.status) && others.length" :key="'ss' + cur.name" :name="cur.name" :runs="others" />
				<NcActivity :key="'ac' + cur.name" doctype="NC Costing Run" :name="cur.name" />
			</template>
			<p v-else class="mut">{{ arg ? __("Không thấy lần tính {0}.", [arg]) : __("Chọn một lần tính ở danh sách.") }}</p>
		</section>
		<NcConfirm v-if="dlg" :title="dlg.title" :ok-label="dlg.ok" :identity="{ name: cur.title, code: cur.name, sub: String(cur.fiscal_year) }" :consequence="dlg.text" :warnings="dlg.warnings || []" :busy="busy" :valid="dlg.kind === 'start' ? dlg.count > 0 : dlg.kind === 'lock' || !!newTitle.trim()" :error="dlgError" @close="dlg = null" @ok="confirmed">
			<div v-if="dlg.skip && dlg.skip.length" class="note w"><strong>{{ __("{0} dịch vụ chưa có bộ định mức đã khóa, sẽ không được tính:", [dlg.skip.length]) }}</strong><ul style="max-height:220px;overflow:auto"><li v-for="(x, i) in dlg.skip" :key="i">{{ x.service_name || x.service }} · {{ x.department_name || x.department || "—" }}</li></ul></div>
			<p v-if="needsSettings(dlgError)"><a class="b s" href="#qt.ts/sua">{{ __("Mở Tham số vận hành") }}</a></p>
			<label v-if="dlg.kind === 'dup' || dlg.kind === 'name'">{{ dlg.kind === "name" ? __("Tên lần tính") : __("Tên lần tính mới") }} *<input v-model="newTitle" type="text" /></label>
		</NcConfirm>
	</NcScreen>
</template>

<script>
import { computed, onBeforeUnmount, ref, watch } from "vue";
import NcScreen from "../../components/NcScreen.vue";
import NcConfirm from "../../components/NcConfirm.vue";
import NcForm from "../../components/NcForm.vue";
import NcName from "../../components/NcName.vue";
import NcActivity from "../../components/NcActivity.vue";
import RunInfo from "./RunInfo.vue";
import RunDiff from "./RunDiff.vue";
import RunSuggest from "./RunSuggest.vue";
import { call, getList, setValue } from "../../api.js";
import { useCanCreate, useLoad, toast, toastNext } from "../../load.js";
import { nameMap } from "../../names.js";
import { dg, n0, ngay, nk, pc } from "../../format.js";
import { canOpen } from "../../routes.js";
import { __ } from "../../i18n.js";

const KIND = { error: "Lỗi", warn: "Có cảnh báo", ok: "Thành công" };
const TONE = { error: "e", warn: "w", ok: "" };
const kindOf = (r) => (r.calc_status === "Lỗi" ? "error" : r.warnings.length || r.calc_status === "Cảnh báo" ? "warn" : "ok");
// tc.tg.kq/<mã> (SCR-DSK-022; NORM-115 UI 3.8): lần tính đang chọn nằm trong địa chỉ. Màn hình không dựng lại khi đổi lần tính
// (views/index.js `keep`), nên danh sách giữ vị trí cuộn. Ghi qua start_costing, lock_run, verify_snapshot, duplicate_run.
export default {
	name: "TcRuns",
	components: { NcScreen, NcConfirm, NcForm, NcName, NcActivity, RunInfo, RunDiff },
	props: { arg: { type: String, default: "" }, readOnly: Boolean },
	setup(props) {
		const { state, data, error, reload, refresh } = useLoad(async () => {
			const rows = await getList("NC Costing Run", null, ["name", "title", "fiscal_year", "status", "progress", "creation", "modified", "owner", "based_on_run"], { order_by: "creation desc", limit_page_length: 0 });
			const who = await nameMap("User", "full_name", rows.map((r) => r.owner));
			return rows.map((r) => ({ ...r, owner_label: who[r.owner] }));
		});
		const q = ref("");
		const detail = ref(null);
		const note = ref("");
		const msg = ref("");
		const busy = ref(false);
		const dlg = ref(null);
		const dlgError = ref("");
		const newTitle = ref("");
		const opened = ref("");
		const sysOf = ref("");
		const only = ref(""); // lọc theo nhãn tình trạng
		const results = computed(() => (detail.value ? detail.value.results : []));
		const diffs = ref([]);
		const runs = computed(() => data.value || []);
		const cur = computed(() => runs.value.find((r) => r.name === props.arg) || null);
		let token = 0;
		let timer = 0;
		async function loadResults() {
			const my = ++token;
			if (!props.arg || props.arg === "+" || props.arg.startsWith("sua:")) return void (detail.value = null);
			try {
				const r = await call("normcore.api.costing.get_run_results", { run: props.arg });
				if (my === token) detail.value = r;
			} catch (e) {
				if (my === token) note.value = e.message;
			}
		}
		watch(() => props.arg, () => {
			detail.value = null;
			note.value = msg.value = opened.value = sysOf.value = only.value = "";
			diffs.value = [];
			loadResults();
		}, { immediate: true });
		// Đang tính: hỏi tiến độ mỗi 3 giây tới khi xong.
		watch(() => cur.value && cur.value.status, (st) => {
			clearInterval(timer);
			if (st !== "Đang tính") return;
			timer = setInterval(async () => {
				await refresh();
				if (cur.value && cur.value.status !== "Đang tính") loadResults();
			}, 3000);
		});
		onBeforeUnmount(() => clearInterval(timer));
		// #tc.tg.kq/+ thêm mới, #tc.tg.kq/sua:<mã> sửa đầu vào (NORM-115 T61); về danh sách thì nạp lại.
		const editing = computed(() => props.arg === "+" || props.arg.startsWith("sua:"));
		watch(editing, (v) => v || refresh());
		const label = () => (cur.value.title || "") + " · " + cur.value.name;
		// Lỗi thiếu cấu hình phụ cấp: có nút mở đúng chỗ khai (YC-15); người không mở được thì chỉ thấy câu báo.
		const needsSettings = (text) => String(text || "").includes("Tham số vận hành") && canOpen("qt.ts");
		return {
			RunSuggest, needsSettings,
			canOpen, canAdd: useCanCreate("NC Costing Run"),
			editing, DONE: ["Đã tính", "Đã khóa"], RUNNABLE: ["Nháp", "Tính lỗi", "Đã tính"], sysOf, diffs, nk, pc,
			canAct: computed(() => !props.readOnly && !!cur.value && !cur.value.based_on_run),
			blocked: computed(() => (cur.value && cur.value.status === "Đã tính" && !cur.value.based_on_run && detail.value && detail.value.recon_blocked) || 0),
			scenarios: computed(() => runs.value.filter((r) => r.based_on_run && r.based_on_run === props.arg)),
			others: computed(() => runs.value.filter((r) => r.name !== props.arg && ["Đã tính", "Đã khóa"].includes(r.status))),
			askName: () => ((newTitle.value = cur.value.title || ""), (dlgError.value = ""), (dlg.value = { kind: "name", title: __("Đổi tên lần tính"), ok: __("Đổi tên"), text: "" })), link: (name) => "#tc.tg.kq/" + encodeURIComponent(name),
			record: computed(() => (props.arg.startsWith("sua:") ? props.arg.slice(4) : "")),
			state, error, reload, cur, q, detail, note, msg, busy, dlg, dlgError, newTitle, opened, dg, n0, ngay, __,
			shown: computed(() => {
				const t = q.value.trim().toLowerCase();
				return runs.value.filter((r) => !t || [r.name, r.title, r.status, r.owner_label].join(" ").toLowerCase().includes(t));
			}),
			tone: (st) => (st === "Đã khóa" ? "p" : st === "Tính lỗi" ? "e" : "t"),
			results,
			info: computed(() => (detail.value && detail.value.run) || null),
			only, kindOf, KIND, TONE,
			toggle: (r) => (opened.value = opened.value === r.name ? "" : r.name),
			// Số đếm lấy cùng nguồn với nhãn từng dòng nên luôn khớp (N15).
			groups: computed(() => Object.keys(KIND).map((key) => ({ key, label: __(KIND[key]), tone: TONE[key], count: results.value.filter((r) => kindOf(r) === key).length })).filter((g) => g.count)),
			askStart: async () => {
				busy.value = true;
				note.value = dlgError.value = "";
				try {
					const r = await call("normcore.api.costing.check_scope", { run: props.arg });
					const n = r.eligible.length;
					const services = new Set(r.eligible.map((x) => x.service)).size;
					const again = cur.value.status === "Đã tính";
					dlg.value = {
						kind: "start", title: __("Chạy tính giá"), count: n, skip: r.ineligible,
						ok: r.ineligible.length ? __("Chỉ tính dịch vụ đủ điều kiện") : __("Chạy tính giá"),
						text: n ? (n > services ? __("Tính giá cho {0} dịch vụ, {1} dòng tính theo khoa.", [services, n]) : __("Tính giá cho {0} dịch vụ đủ điều kiện trong phạm vi.", [n])) + (r.background ? " " + __("Nhiều dịch vụ nên máy chủ tính ngầm, tiến độ hiện ở danh sách.") : "") : __("Chưa có dịch vụ nào trong phạm vi có bộ định mức đã khóa, nên chưa tính được."),
						warnings: again ? [__("Kết quả cũ, các dòng đối soát và giải trình đã ghi của lần này bị thay.")] : [],
					};
				} catch (e) {
					note.value = (e.messages && e.messages.join("\n")) || e.message;
				} finally {
					busy.value = false;
				}
			},
			askLock: () => ((dlgError.value = ""), (dlg.value = { kind: "lock", title: __("Khóa lần tính"), ok: __("Khóa lần tính"), text: __("Số liệu được giữ nguyên và khóa. Sau khi khóa không chạy lại, không sửa được.") })),
			askDup: () => ((newTitle.value = dlgError.value = ""), (dlg.value = { kind: "dup", title: __("Nhân bản lần tính"), ok: __("Nhân bản"), text: __("Tạo lần tính mới ở Nháp, cùng đầu vào và phạm vi, không mang kết quả.") })),
			confirmed: async () => {
				const kind = dlg.value.kind;
				dlgError.value = "";
				busy.value = true;
				try {
					if (kind === "dup") {
						const r = await call("normcore.api.costing.duplicate_run", { run: props.arg, new_title: newTitle.value.trim() });
						dlg.value = null;
						await refresh();
						toastNext(__("Đã nhân bản: {0} · {1}", [newTitle.value.trim(), r.name]));
						location.hash = "#tc.tg.kq/" + encodeURIComponent(r.name);
						return;
					}
					let done = __("Đã khóa lần tính: {0}", [label()]);
					if (kind === "name") {
						await setValue("NC Costing Run", props.arg, "title", newTitle.value.trim());
						done = __("Đã đổi tên lần tính");
					} else if (kind === "start") {
						const r = await call("normcore.api.costing.start_costing", { run: props.arg, confirm_ineligible: dlg.value.skip.length ? 1 : 0 });
						done = r.enqueued ? __("Đã bắt đầu tính: {0}", [label()]) : r.status === "Tính lỗi" ? __("Tính bị lỗi: {0}", [label()]) : __("Đã tính xong: {0}", [label()]);
						if (r.skipped) done += " · " + __("bỏ qua {0} dịch vụ", [r.skipped]);
						msg.value = "";
						diffs.value = [];
					} else await call("normcore.api.costing.lock_run", { run: props.arg });
					dlg.value = null;
					toast(done);
					await refresh();
					await loadResults();
				} catch (e) {
					dlgError.value = (e.messages && e.messages.join(" · ")) || e.message;
				} finally {
					busy.value = false;
				}
			},
			verify: async () => {
				busy.value = true;
				note.value = msg.value = "";
				try {
					const r = await call("normcore.api.costing.verify_snapshot", { run: props.arg });
					diffs.value = r.diffs || [];
					msg.value = r.diff_count ? __("Số liệu đã khóa lệch {0} chỗ khi tính lại.", [r.diff_count]) : __("Số liệu đã khóa khớp khi tính lại: {0} dịch vụ, {1} dòng chi phí, {2} dòng đối soát, không có khác biệt.", [r.services, r.lines, r.recon_lines]);
				} catch (e) {
					note.value = e.message;
				} finally {
					busy.value = false;
				}
			},
		};
	},
};
</script>
