<template>
	<NcForm v-if="editing" :key="arg" doctype="NC Costing Run" :name="record" :label="__('lần tính giá')" :back="record ? link(record) : '#tc.tg.kq'" :open="link" :intro="__('Bỏ trống phạm vi khoa và dịch vụ thì tính mọi dịch vụ đủ điều kiện. Lưu xong bấm Chạy tính giá ở màn danh sách.')" :frozen-text="__('Lần tính đã chạy nên không sửa đầu vào được. Nhân bản để tính với đầu vào khác.')" :read-only="readOnly" />
	<NcScreen v-else :title="__('Các lần tính giá')" :sub="__('Chạy, khóa và xem kết quả từng lần tính.')" :state="state" :error="error" :read-only="readOnly" @retry="reload">
		<section class="card" style="flex:1 1 320px;max-width:420px">
			<h2>{{ __("Lần tính") }}</h2>
			<div v-if="!readOnly" class="bs"><a class="b p" href="#tc.tg.kq/+">{{ __("Tạo lần tính giá") }}</a></div>
			<label>{{ __("Tìm") }}<input v-model="q" type="search" :placeholder="__('Tên, mã hoặc trạng thái')" /></label>
			<ul class="ql sc">
				<li v-for="r in shown" :key="r.name">
					<a class="q" :class="{ on: arg === r.name }" :aria-current="arg === r.name ? 'true' : null" :href="'#tc.tg.kq/' + encodeURIComponent(r.name)">
						<b>{{ r.title || r.name }}</b><span>{{ r.name }} · {{ ngay(r.creation) }} · {{ r.owner_label || r.owner }}</span><span class="tag" :class="tone(r.status)">{{ r.status }}{{ r.status === "Đang tính" ? " · " + n0(r.progress) + "%" : "" }}</span>
					</a>
				</li>
			</ul>
			<p v-if="!shown.length" class="mut">{{ __("Không có lần tính giá nào.") }}</p>
		</section>
		<section class="card" style="flex:2 1 620px">
			<template v-if="cur">
				<h2><NcName :name="cur.title" :code="cur.name" /> <span class="tag" :class="tone(cur.status)">{{ cur.status }}</span></h2>
				<p class="mut">{{ __("Tạo ngày {0} bởi {1}", [ngay(cur.creation), cur.owner_label || cur.owner]) }}</p>
				<div v-if="!readOnly" class="acts">
					<button v-if="cur.status === 'Nháp' || cur.status === 'Tính lỗi'" type="button" class="b p" :disabled="busy" @click="askStart">{{ __("Chạy tính giá") }}</button>
					<button v-if="cur.status === 'Đã tính'" type="button" class="b p" :disabled="busy" @click="askLock">{{ __("Khóa lần tính") }}</button>
					<button type="button" class="b" :disabled="cur.status !== 'Đã khóa' || busy" :title="cur.status !== 'Đã khóa' ? __('Chỉ kiểm tra được khi lần tính đã khóa') : null" @click="verify">{{ __("Kiểm tra số liệu đã khóa") }}</button>
					<button type="button" class="b" :disabled="busy" @click="askDup">{{ __("Nhân bản") }}</button>
					<a v-if="cur.status === 'Nháp' || cur.status === 'Tính lỗi'" class="b" :href="'#tc.tg.kq/sua:' + encodeURIComponent(cur.name)">{{ __("Sửa đầu vào") }}</a>
				</div>
				<div class="acts">
					<a v-if="!DONE.includes(cur.status)" class="b s" :href="'#tc.tg.thieu/' + encodeURIComponent(cur.name)">{{ __("Dữ liệu còn thiếu") }}</a>
					<template v-if="DONE.includes(cur.status)">
						<a class="b s" :href="'#tc.ds.cp/' + encodeURIComponent(cur.name)">{{ __("Đối soát chi phí") }}</a>
						<a class="b s" :href="'#tc.ds.vc/' + encodeURIComponent(cur.name)">{{ __("Đối soát vật chất") }}</a>
						<a class="b s" :href="'#tc.gia.ss/' + encodeURIComponent(cur.name)">{{ __("So sánh giá") }}</a>
					</template>
					<a v-if="cur.status === 'Đã khóa' && !readOnly" class="b s" :href="'#tc.gia.pa/+' + encodeURIComponent(cur.name)">{{ __("Lập phương án giá") }}</a>
				</div>
				<p v-if="note" class="note e pre" role="alert">{{ note }}</p>
				<p v-if="msg" class="note" role="status">{{ msg }}</p>
				<ul v-if="info && info.run_warnings.length" class="note w"><li v-for="(w, i) in info.run_warnings" :key="i">{{ w }}</li></ul>
				<div class="tw">
					<table class="t">
						<thead><tr><th>{{ __("Dịch vụ") }}</th><th>{{ __("Khoa") }}</th><th>{{ __("Tình trạng") }}</th><th class="num">{{ __("Giá thành đầy đủ") }}</th><th class="num">{{ __("Giá tính") }}</th><th class="num">{{ __("Giá làm tròn") }}</th><th></th></tr></thead>
						<tbody>
							<template v-for="r in results" :key="r.name">
								<tr>
									<td><NcName :name="r.service_name" :code="r.service" /></td><td>{{ r.department_name || r.department }}</td>
									<td><button v-if="warnOf(r).length" type="button" class="tag" :class="r.calc_status === 'Lỗi' ? 'e' : 'w'" :aria-expanded="opened === r.name ? 'true' : 'false'" @click="opened = opened === r.name ? '' : r.name">{{ r.calc_status === "Lỗi" ? __("Lỗi") : __("Cảnh báo ({0})", [warnOf(r).length]) }}</button><span v-else class="tag">{{ r.calc_status }}</span></td>
									<td class="num">{{ dg(r.full_cost) }}</td><td class="num">{{ dg(r.calculated_price) }}</td><td class="num">{{ dg(r.rounded_price) }}</td>
									<td><a class="b s" :href="'#tc.tg.gt/' + encodeURIComponent(r.name)">{{ __("Giải trình") }}</a></td>
								</tr>
								<tr v-if="opened === r.name"><td colspan="7"><ul class="note w"><li v-for="(w, i) in warnOf(r)" :key="i">{{ w }}</li></ul></td></tr>
							</template>
							<tr v-if="!results.length"><td colspan="7" class="mut">{{ detail ? __("Lần tính này chưa có kết quả.") : __("Đang tải…") }}</td></tr>
						</tbody>
					</table>
				</div>
			</template>
			<p v-else class="mut">{{ arg ? __("Không thấy lần tính {0}.", [arg]) : __("Chọn một lần tính ở danh sách.") }}</p>
		</section>
		<NcConfirm v-if="dlg" :title="dlg.title" :ok-label="dlg.ok" :identity="{ name: cur.title, code: cur.name, sub: String(cur.fiscal_year) }" :consequence="dlg.text" :busy="busy" :valid="dlg.kind !== 'dup' || !!newTitle.trim()" :error="dlgError" @close="dlg = null" @ok="confirmed">
			<label v-if="dlg.kind === 'dup'">{{ __("Tên lần tính mới") }} *<input v-model="newTitle" type="text" /></label>
		</NcConfirm>
	</NcScreen>
</template>

<script>
import { computed, onBeforeUnmount, ref, watch } from "vue";
import NcScreen from "../../components/NcScreen.vue";
import NcConfirm from "../../components/NcConfirm.vue";
import NcForm from "../../components/NcForm.vue";
import NcName from "../../components/NcName.vue";
import { call, getList } from "../../api.js";
import { useLoad, toast, toastNext } from "../../load.js";
import { nameMap } from "../../names.js";
import { dg, n0, ngay } from "../../format.js";
import { __ } from "../../i18n.js";

// tc.tg.kq/<mã> (SCR-DSK-022; NORM-115 UI 3.8): lần tính đang chọn nằm trong địa chỉ. Màn hình không dựng lại khi đổi lần tính
// (views/index.js `keep`), nên danh sách giữ vị trí cuộn. Ghi qua start_costing, lock_run, verify_snapshot, duplicate_run.
export default {
	name: "TcRuns",
	components: { NcScreen, NcConfirm, NcForm, NcName },
	props: { arg: { type: String, default: "" }, readOnly: Boolean },
	setup(props) {
		const { state, data, error, reload, refresh } = useLoad(async () => {
			const rows = await getList("NC Costing Run", null, ["name", "title", "fiscal_year", "status", "progress", "creation", "owner"], { order_by: "creation desc", limit_page_length: 0 });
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
			note.value = msg.value = opened.value = "";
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
		return {
			editing, DONE: ["Đã tính", "Đã khóa"], link: (name) => "#tc.tg.kq/" + encodeURIComponent(name),
			record: computed(() => (props.arg.startsWith("sua:") ? props.arg.slice(4) : "")),
			state, error, reload, cur, q, detail, note, msg, busy, dlg, dlgError, newTitle, opened, dg, n0, ngay, __,
			shown: computed(() => {
				const t = q.value.trim().toLowerCase();
				return runs.value.filter((r) => !t || [r.name, r.title, r.status, r.owner_label].join(" ").toLowerCase().includes(t));
			}),
			tone: (st) => (st === "Đã khóa" ? "p" : st === "Tính lỗi" ? "e" : "t"),
			results: computed(() => (detail.value ? detail.value.results : [])),
			info: computed(() => (detail.value && detail.value.run) || null),
			warnOf: (r) => (r.warnings && r.warnings.length ? r.warnings : r.calc_message ? String(r.calc_message).split("\n").filter(Boolean) : []),
			askStart: async () => {
				let n = "…";
				try {
					n = (await call("normcore.api.costing.check_scope", { run: props.arg })).eligible.length;
				} catch (e) {
					/* hộp vẫn mở, câu hậu quả không nêu số dịch vụ */
				}
				dlgError.value = "";
				dlg.value = { kind: "start", title: __("Chạy tính giá"), ok: __("Chạy tính giá"), text: __("Tính lại giá cho {0} dịch vụ trong phạm vi lần tính. Kết quả cũ của lần này bị thay.", [n]) };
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
					await call("normcore.api.costing." + (kind === "start" ? "start_costing" : "lock_run"), { run: props.arg });
					dlg.value = null;
					toast(kind === "start" ? __("Đã bắt đầu tính: {0}", [label()]) : __("Đã khóa lần tính: {0}", [label()]));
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
					msg.value = r.diff_count ? __("Số liệu đã khóa lệch {0} chỗ khi tính lại.", [r.diff_count]) : __("Số liệu đã khóa khớp khi tính lại: {0} dịch vụ, {1} dòng, không có khác biệt.", [r.services, r.lines]);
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
