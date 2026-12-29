<template>
	<NcScreen :title="__('Nhật ký')" :sub="__('Sự kiện hệ thống, chỉ đọc. Lọc theo người, loại bản ghi, khoảng ngày.')" :state="state" :error="error" read-only @retry="reload">
		<section class="card" style="flex:1 1 560px">
			<form class="seg" @submit.prevent="apply">
				<label>{{ __("Người dùng") }} <input v-model="f.user" type="text" /></label>
				<label>{{ __("Loại bản ghi") }} <input v-model="f.ref_doctype" type="text" /></label>
				<label>{{ __("Từ ngày") }} <input v-model="f.from_time" type="date" /></label>
				<label>{{ __("Đến ngày") }} <input v-model="f.to_time" type="date" /></label>
				<button type="submit" class="b">{{ __("Lọc") }}</button>
			</form>
			<div class="tw">
				<table class="t">
					<thead><tr><th>{{ __("Thời điểm") }}</th><th>{{ __("Người") }}</th><th>{{ __("Sự kiện") }}</th><th>{{ __("Bản ghi") }}</th><th>{{ __("Chuyển") }}</th><th>{{ __("Ghi chú") }}</th></tr></thead>
					<tbody>
						<tr v-for="e in rows" :key="e.name">
							<td class="nw">{{ ngay(e.event_time) }} {{ String(e.event_time).slice(11, 16) }}</td><td>{{ e.user }}</td><td>{{ e.event_label || e.event_type }}</td>
							<td>{{ e.ref_doctype }} · {{ e.ref_name }}</td><td>{{ e.from_state || "" }}{{ e.to_state ? " → " + e.to_state : "" }}</td><td>{{ e.detail || "" }}</td>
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
import { call } from "../../api.js";
import { useLoad } from "../../load.js";
import { ngay } from "../../format.js";
import { __ } from "../../i18n.js";

// ks.nk (SCR-DSK-030): audit.get_events, chỉ đọc.
export default {
	name: "KsAudit",
	components: { NcScreen },
	setup() {
		const f = reactive({ user: "", ref_doctype: "", from_time: "", to_time: "" });
		const applied = ref(0);
		const PAGE = 50;
		const start = ref(0);
		const filters = () => ({ user: f.user || null, ref_doctype: f.ref_doctype || null, from_time: f.from_time || null, to_time: f.to_time || null });
		// Mới nhất trước, 50 dòng một trang, tổng số từ máy chủ (NORM-115 L2).
		const { state, data, error, reload } = useLoad(async () => {
			const [rows, total] = await Promise.all([
				call("normcore.api.audit.get_events", { ...filters(), limit: PAGE, order: "desc", start: start.value }),
				call("normcore.api.audit.count_events", filters()),
			]);
			return { rows, total };
		}, [applied]);
		const go = (d) => {
			start.value = Math.max(0, start.value + d * PAGE);
			applied.value++;
		};
		return {
			f, PAGE, start, go, total: computed(() => (data.value ? data.value.total : 0)),
			apply: () => ((start.value = 0), applied.value++),
			rows: computed(() => (data.value ? data.value.rows : [])), state, error, reload, ngay, __,
		};
	},
};
</script>
