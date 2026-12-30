<template>
	<section class="card" style="flex:1 1 100%" :aria-label="__('So sánh phiên bản')">
		<div class="acts" style="justify-content:space-between"><h2>{{ __("So sánh phiên bản") }}</h2>
			<button v-if="closable" type="button" class="b s" @click="$emit('close')">{{ __("Đóng so sánh") }}</button></div>
		<form class="tbar" @submit.prevent="run">
			<label>{{ __("Phiên bản gốc") }}<select v-model="a"><option value="">—</option><option v-for="v in versions" :key="v.name" :value="v.name">{{ nameOf(v) }}</option></select></label>
			<button type="button" class="b s" :disabled="busy || !a || !b" :title="__('Đổi chiều so sánh')" @click="swap">⇄ {{ __("Đổi chiều") }}</button>
			<label>{{ __("Phiên bản so") }}<select v-model="b"><option value="">—</option><option v-for="v in versions" :key="v.name" :value="v.name">{{ nameOf(v) }}</option></select></label>
			<button type="submit" class="b p" :disabled="busy || !a || !b || a === b">{{ __("So sánh") }}</button>
		</form>
		<p v-if="versions.length === 1" class="mut">{{ __("Quy trình này mới có một phiên bản, chưa có gì để so.") }}</p>
		<p v-if="note" class="note e pre" role="alert">{{ note }}</p>
		<p v-if="busy" class="mut" role="status">{{ __("Đang so sánh…") }}</p>
		<div v-if="r" ref="box">
			<p><NcName :name="r.base.service_name" :code="r.base.name" /> <span class="mut">v{{ r.base.version_no }} · {{ r.base.workflow_state }}</span> → <NcName :name="r.target.service_name" :code="r.target.name" /> <span class="mut">v{{ r.target.version_no }} · {{ r.target.workflow_state }}</span></p>
			<ul><li v-for="l in summary" :key="l">{{ l }}</li></ul>
			<div class="acts">
				<label><input v-model="only" type="checkbox" /> {{ __("Chỉ hiện khác biệt") }}</label>
				<button type="button" class="b s" :disabled="!total" @click="jump(-1)">{{ __("‹ Khác biệt trước") }}</button>
				<button type="button" class="b s" :disabled="!total" @click="jump(1)">{{ __("Khác biệt sau ›") }}</button>
				<span class="mut">{{ total ? __("{0}/{1} khác biệt. Phím tắt: Alt+← và Alt+→.", [at + 1, total]) : __("Hai phiên bản giống nhau.") }}</span>
			</div>
			<h3>{{ __("Các phần văn bản") }}</h3>
			<div v-for="s in shown(r.sections)" :key="s.key" class="sp" style="padding:12px 14px;margin-bottom:8px" :data-doi="s.status === 'same' ? null : ''" tabindex="-1">
				<b>{{ s.label }}</b> <span class="tag" :class="TONE[s.status]">{{ __(STATUS[s.status]) }}</span>
				<div v-if="s.status !== 'same'" style="display:grid;grid-template-columns:repeat(auto-fit,minmax(260px,1fr));gap:14px;margin-top:8px">
					<div><small class="mut">v{{ r.base.version_no }}</small><p class="pre">{{ plainText(s.old) || "—" }}</p></div>
					<div><small class="mut">v{{ r.target.version_no }}</small><p class="pre">{{ plainText(s.new) || "—" }}</p></div>
				</div>
			</div>
			<p v-if="!shown(r.sections).length" class="mut">{{ __("Không có phần nào khác.") }}</p>
			<h3>{{ __("Các bước") }}</h3>
			<div class="tw"><table class="t">
				<thead><tr><th>{{ __("Mã") }}</th><th>{{ __("Giai đoạn") }}</th><th>{{ __("Tên bước") }}</th><th>{{ __("Trạng thái") }}</th><th>{{ __("Thay đổi") }}</th></tr></thead>
				<tbody>
					<tr v-for="s in shown(r.steps)" :key="s.step_id" :data-doi="isSame(s) ? null : ''" tabindex="-1">
						<td class="mut">{{ s.step_id }}</td><td>{{ (s.new || s.old).phase }}</td><td><s v-if="s.status === 'removed'">{{ s.old.step_title }}</s><template v-else>{{ s.new.step_title }}</template></td>
						<td><span class="tag" :class="TONE[s.status]">{{ __(STATUS[s.status]) }}</span> <span v-if="s.moved" class="tag w">{{ __("Đổi vị trí {0} → {1}", [s.old_idx + 1, s.new_idx + 1]) }}</span></td>
						<td><p v-for="f in s.fields" :key="f" class="pre"><b>{{ __(FIELD[f]) }}</b>: <s>{{ show(f, s.old[f]) }}</s> → {{ show(f, s.new[f]) }}</p>
							<p v-if="s.status === 'added' || s.status === 'removed'" class="pre">{{ (s.new || s.old).description }}</p>
							<small v-if="resourceChanges(s.step_id)" class="mut">{{ __("{0} dòng nguồn lực khác", [resourceChanges(s.step_id)]) }}</small></td>
					</tr>
					<tr v-if="!shown(r.steps).length"><td colspan="5" class="mut">{{ __("Không có bước nào khác.") }}</td></tr>
				</tbody>
			</table></div>
			<h3>{{ __("Nguồn lực") }}</h3>
			<div class="tw"><table class="t">
				<thead><tr><th>{{ __("Mã dòng") }}</th><th>{{ __("Bước") }}</th><th>{{ __("Loại") }}</th><th>{{ __("Tên") }}</th><th class="num">{{ __("Số lượng") }}</th><th>{{ __("Đơn vị") }}</th><th class="num">{{ __("Số người") }}</th><th>{{ __("Trạng thái") }}</th></tr></thead>
				<tbody>
					<tr v-for="x in shown(r.resources)" :key="x.resource_row_id" :data-doi="x.status === 'same' ? null : ''" tabindex="-1">
						<td class="mut">{{ x.resource_row_id }}</td>
						<td v-for="f in COLS" :key="f" :class="{ num: NUMBER.includes(f) }"><template v-if="x.fields.includes(f)"><s>{{ show(f, x.old[f]) }}</s> → </template>{{ show(f, (x.new || x.old)[f]) }}
							<small v-if="f === 'resource_text' && x.fields.includes('linked_name')" class="mut">{{ __("Liên kết: {0} → {1}", [x.old.linked_name || "—", x.new.linked_name || "—"]) }}</small></td>
						<td><span class="tag" :class="TONE[x.status]">{{ __(STATUS[x.status]) }}</span></td>
					</tr>
					<tr v-if="!shown(r.resources).length"><td colspan="8" class="mut">{{ __("Không có nguồn lực nào khác.") }}</td></tr>
				</tbody>
			</table></div>
		</div>
	</section>
</template>

<script>
import { computed, nextTick, onBeforeUnmount, onMounted, ref, watch } from "vue";
import NcName from "./NcName.vue";
import { call } from "../api.js";
import { useWork } from "../load.js";
import { plainText } from "../approval.js";
import { nq } from "../format.js";
import { __ } from "../i18n.js";

const STATUS = { same: "Không đổi", added: "Thêm", removed: "Bỏ", changed: "Sửa" };
const TONE = { same: "", added: "t", removed: "e", changed: "w" };
const FIELD = { phase: "Giai đoạn", step_title: "Tên bước", description: "Mô tả", reference_minutes: "Số phút tham khảo" };
const COLS = ["step_id", "resource_type", "resource_text", "quantity", "uom", "headcount"];
const NUMBER = ["quantity", "headcount", "reference_minutes"];
// So hai phiên bản của một quy trình (SCR-DSK-011, FR-WF-010): procedure.list_versions, compare_versions.
// Dùng ở màn So sánh phiên bản và mở ngay tại chỗ từ màn soạn, màn xem.
export default {
	name: "VersionDiff",
	components: { NcName },
	props: { procedure: { type: String, required: true }, base: { type: String, default: "" }, target: { type: String, default: "" }, closable: Boolean },
	emits: ["close"],
	setup(props, { emit }) {
		const a = ref(props.base);
		const b = ref(props.target);
		const versions = ref([]);
		const r = ref(null);
		const only = ref(true);
		const at = ref(-1);
		const total = ref(0);
		const box = ref(null);
		const { busy, note, work } = useWork();
		const isSame = (x) => x.status === "same" && !x.moved;
		const marks = () => (box.value ? [...box.value.querySelectorAll("[data-doi]")] : []);
		const run = () =>
			work(async () => {
				r.value = null;
				r.value = await call("normcore.api.procedure.compare_versions", { base: a.value, target: b.value });
				at.value = -1;
				await nextTick();
				total.value = marks().length;
			});
		function jump(step) {
			const all = marks();
			if (!all.length) return;
			at.value = at.value < 0 ? (step > 0 ? 0 : all.length - 1) : (at.value + step + all.length) % all.length;
			all[at.value].scrollIntoView({ block: "center", behavior: "smooth" });
			all[at.value].focus({ preventScroll: true });
		}
		const onKey = (e) => {
			if (e.key === "Escape" && props.closable && !document.querySelector("#nc-app [role=dialog]")) emit("close");
			if (!r.value || !e.altKey || !["ArrowLeft", "ArrowRight"].includes(e.key)) return;
			e.preventDefault(); // Alt+← mặc định là lùi trang
			jump(e.key === "ArrowRight" ? 1 : -1);
		};
		onMounted(() => window.addEventListener("keydown", onKey));
		onBeforeUnmount(() => window.removeEventListener("keydown", onKey));
		watch(() => props.procedure, () => work(async () => (versions.value = await call("normcore.api.procedure.list_versions", { procedure: props.procedure }))), { immediate: true });
		if (a.value && b.value) run();
		return {
			a, b, versions, r, only, at, total, box, busy, note, run, jump, isSame, plainText, STATUS, TONE, FIELD, COLS, NUMBER, __,
			swap: () => (([a.value, b.value] = [b.value, a.value]), run()),
			nameOf: (v) => ["v" + v.version_no, v.workflow_state, v.decision_no].filter(Boolean).join(" · "),
			shown: (rows) => (only.value ? rows.filter((x) => !isSame(x)) : rows),
			show: (f, v) => (v == null || v === "" ? "—" : NUMBER.includes(f) ? nq(v) : v),
			resourceChanges: (id) => r.value.resources.filter((x) => x.status !== "same" && [x.step_id, (x.old || {}).step_id].includes(id)).length,
			summary: computed(() => [["sections", "Phần"], ["steps", "Bước"], ["resources", "Nguồn lực"]].map(([k, l]) => __("{0}: thêm {1}, bỏ {2}, sửa {3}", [__(l), r.value.summary[k].added, r.value.summary[k].removed, r.value.summary[k].changed]))),
		};
	},
};
</script>
