<template>
	<NcScreen :title="__('Nhật ký')" :sub="__('Sự kiện hệ thống, chỉ đọc. Lọc theo người, loại sự kiện, bản ghi, khoảng ngày.')" :state="state" :error="error" read-only @retry="reload">
		<section class="card" style="flex:1 1 560px">
			<form class="seg" @submit.prevent="apply">
				<NcPicker v-model="f.user" doctype="User" title-field="full_name" :label="__('Người dùng')" />
				<label>{{ __("Loại bản ghi") }}
					<select v-model="f.ref_doctype"><option value="">{{ __("Tất cả") }}</option><option v-for="d in DOCTYPES" :key="d[0]" :value="d[0]">{{ d[1] }}</option></select></label>
				<label>{{ __("Mã bản ghi") }} <input v-model="f.ref_name" type="text" /></label>
				<label>{{ __("Loại sự kiện") }}
					<select v-model="f.event_type"><option value="">{{ __("Tất cả") }}</option><option v-for="t in EVENTS" :key="t" :value="t">{{ t }}</option></select></label>
				<label>{{ __("Từ ngày") }} <input v-model="f.from_time" type="date" /></label>
				<label>{{ __("Đến ngày") }} <input v-model="f.to_time" type="date" /></label>
				<button type="submit" class="b">{{ __("Lọc") }}</button>
			</form>
			<div class="tw">
				<table class="t">
					<thead><tr><th>{{ __("Thời điểm") }}</th><th>{{ __("Người") }}</th><th>{{ __("Sự kiện") }}</th><th>{{ __("Bản ghi") }}</th><th>{{ __("Chuyển") }}</th><th>{{ __("Ghi chú") }}</th></tr></thead>
					<tbody>
						<tr v-for="e in rows" :key="e.name">
							<td class="nw">{{ ngay(e.event_time) }} {{ String(e.event_time).slice(11, 16) }}</td><td>{{ e.user_label || e.user }}</td><td>{{ e.event_label || e.event_type }}</td>
							<td><NcName :name="labelOf(e.ref_doctype)" :code="e.ref_name" /></td><td>{{ e.from_state || "" }}{{ e.to_state ? " → " + e.to_state : "" }}</td><td>{{ e.detail || "" }}<details v-if="e.before_value"><summary>{{ __("Giá trị trước") }}</summary><pre style="max-width:520px;max-height:320px;overflow:auto;white-space:pre-wrap">{{ pretty(e.before_value) }}</pre></details></td>
						</tr>
						<tr v-if="!rows.length"><td colspan="6" class="mut">{{ __("Không có sự kiện phù hợp.") }}</td></tr>
					</tbody>
				</table>
			</div>
			<p class="pager">
				<span class="mut">{{ total ? __("Dòng {0}–{1} trên {2}", [start + 1, Math.min(start + PAGE, total), total]) : "" }}</span>
				<button type="button" class="b" :disabled="start === 0" @click="go(-1)">{{ __("‹ Trước") }}</button>
				<button type="button" class="b" :disabled="start + PAGE >= total" @click="go(1)">{{ __("Sau ›") }}</button>
			</p>
		</section>
	</NcScreen>
</template>

<script>
import { computed, reactive, ref } from "vue";
import NcScreen from "../../components/NcScreen.vue";
import NcPicker from "../../components/NcPicker.vue";
import NcName from "../../components/NcName.vue";
import { nameMap } from "../../names.js";
import { call } from "../../api.js";
import { useLoad } from "../../load.js";
import { ngay } from "../../format.js";
import { __ } from "../../i18n.js";

// Loại bản ghi hay tra ở nhật ký, nhãn tiếng Việt (NORM-115 C2); người kiểm soát không đọc được danh sách DocType.
const DOCTYPES = [
	["NC Clinical Procedure", "Quy trình kỹ thuật"], ["NC Norm Set", "Bộ định mức"], ["NC Time Study", "Phiếu bấm giờ"], ["NC Costing Run", "Lần tính giá"],
	["NC Service Cost", "Kết quả tính giá dịch vụ"], ["NC Price Proposal", "Phương án giá"], ["NC Accounting Import", "Nạp số liệu kế toán"],
	["NC Costing Parameter Set", "Bộ tham số tính giá"], ["NC Settings", "Cài đặt Normcore"], ["NC AI Log", "Nhật ký AI"],
];
const EVENTS = ["Chuyển trạng thái", "Khóa", "Xuất tệp", "Đổi cấu hình", "Gọi AI", "Nhập tệp", "Xóa", "Sửa nội dung"];
// ks.nk (SCR-DSK-030): audit.get_events, chỉ đọc.
export default {
	name: "KsAudit",
	components: { NcScreen, NcPicker, NcName },
	setup() {
		const f = reactive({ user: "", ref_doctype: "", ref_name: "", event_type: "", from_time: "", to_time: "" });
		const applied = ref(0);
		const PAGE = 50;
		const start = ref(0);
		const filters = () => ({ user: f.user || null, ref_doctype: f.ref_doctype || null, ref_name: f.ref_name.trim() || null, event_type: f.event_type || null, from_time: f.from_time || null, to_time: f.to_time || null });
		// Mới nhất trước, 50 dòng một trang, tổng số từ máy chủ (NORM-115 L2).
		const { state, data, error, reload } = useLoad(async () => {
			const [rows, total] = await Promise.all([
				call("normcore.api.audit.get_events", { ...filters(), limit: PAGE, order: "desc", start: start.value }),
				call("normcore.api.audit.count_events", filters()),
			]);
			const who = await nameMap("User", "full_name", rows.map((r) => r.user));
			return { rows: rows.map((r) => ({ ...r, user_label: who[r.user] })), total };
		}, [applied]);
		const go = (d) => {
			start.value = Math.max(0, start.value + d * PAGE);
			applied.value++;
		};
		return {
			f, EVENTS,
			pretty: (v) => {
				try {
					return JSON.stringify(JSON.parse(v), null, 2);
				} catch (e) {
					return v; // không phải JSON thì hiện nguyên văn
				}
			},
			DOCTYPES, labelOf: (d) => (DOCTYPES.find((x) => x[0] === d) || [d, d])[1], PAGE, start, go, total: computed(() => (data.value ? data.value.total : 0)),
			apply: () => ((start.value = 0), applied.value++),
			rows: computed(() => (data.value ? data.value.rows : [])), state, error, reload, ngay, __,
		};
	},
};
</script>
