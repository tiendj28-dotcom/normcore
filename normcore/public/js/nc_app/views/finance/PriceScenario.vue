<template>
	<section class="card" style="flex:1 1 100%">
		<h2>{{ __("Kịch bản điều chỉnh") }}</h2>
		<p v-if="note" class="note e pre" role="alert">{{ note }}</p>
		<template v-if="sc">
			<p><a :href="recordOf('NC Costing Run', sc.name)"><NcName :name="sc.title" :code="sc.name" /></a> <span class="tag t">{{ sc.status }}</span> · {{ __("tạo {0}", [ngayGio(sc.created_on)]) }} · {{ __("{0} thay đổi", [sc.change_count]) }}</p>
			<ul v-if="sc.warnings.length" class="note w"><li v-for="(w, i) in sc.warnings" :key="i">{{ w }}</li></ul>
			<template v-if="sc.changes.length">
				<h3>{{ __("Thay đổi so với lần tính gốc") }}</h3>
				<div class="tw"><table class="t"><thead><tr><th>{{ __("Loại") }}</th><th>{{ __("Dịch vụ") }}</th><th>{{ __("Đối tượng") }}</th><th>{{ __("Trường") }}</th><th class="num">{{ __("Cũ") }}</th><th class="num">{{ __("Mới") }}</th><th>{{ __("Gợi ý nguồn") }}</th></tr></thead>
					<tbody><tr v-for="(c, i) in sc.changes" :key="i"><td>{{ c.change_type }}</td><td>{{ names[c.technical_service] || c.technical_service || "—" }}</td><td>{{ c.target_ref }}</td><td>{{ FIELD[c.field] || c.field || "—" }}</td><td class="num">{{ nq(c.old_value) }}</td><td class="num">{{ nq(c.new_value) }}</td><td><a v-if="c.source_suggestion" :href="recordOf('NC Adjustment Suggestion', c.source_suggestion)">{{ c.source_suggestion }}</a></td></tr></tbody></table></div>
			</template>
			<h3>{{ __("Giá theo kịch bản") }}</h3>
			<label><input v-model="all" type="checkbox" /> {{ __("Hiện mọi dịch vụ") }}</label>
			<div class="tw"><table class="t"><thead><tr><th>{{ __("Dịch vụ") }}</th><th>{{ __("Khoa") }}</th><th class="num">{{ __("Giá gốc") }}</th><th class="num">{{ __("Giá kịch bản") }}</th><th class="num">{{ __("Chênh") }}</th></tr></thead>
				<tbody><tr v-for="r in rows" :key="r.technical_service + r.department"><td><NcName :name="r.service_name" :code="r.technical_service" /></td><td>{{ r.department }}</td><td class="num">{{ dg(r.base_price) }}</td><td class="num">{{ dg(r.scenario_price) }}</td><td class="num">{{ r.diff == null ? "—" : dg(r.diff) + (r.diff_pct == null ? "" : " · " + n2(r.diff_pct) + "%") }}</td></tr>
					<tr v-if="!rows.length"><td colspan="5" class="mut">{{ sc.rows.length ? __("Chưa có dịch vụ nào đổi giá.") : __("Kịch bản chưa có thay đổi nào. Chấp nhận một gợi ý để tính lại giá.") }}</td></tr></tbody></table></div>
		</template>
		<p v-else class="mut">{{ __("Chưa có kịch bản. Chấp nhận một gợi ý sẽ tự tạo kịch bản; lần tính gốc không đổi.") }}</p>
		<div class="bs">
			<button v-if="can" type="button" class="b" :disabled="busy" @click="sc ? ((asking = true), (dlgError = '')) : create()">{{ sc ? __("Bắt đầu kịch bản mới") : __("Tạo kịch bản") }}</button>
		</div>
		<NcConfirm v-if="asking" :title="__('Bắt đầu kịch bản mới')" :ok-label="__('Tạo kịch bản mới')" :identity="{ name: sc.title, code: sc.name }" :consequence="__('Kịch bản hiện tại được giữ, nhưng gợi ý chấp nhận từ nay ghi vào kịch bản mới.')" :busy="busy" :error="dlgError" @close="asking = false" @ok="create" />
	</section>
	<RunDiff v-if="sc && sc.status === 'Đã tính'" :name="run" :runs="[{ name: sc.name, title: sc.title, status: sc.status }]" style="flex:1 1 100%" />
</template>

<script>
import { computed, ref, watch } from "vue";
import NcConfirm from "../../components/NcConfirm.vue";
import NcName from "../../components/NcName.vue";
import RunDiff from "./RunDiff.vue";
import { call } from "../../api.js";
import { useWork, toast } from "../../load.js";
import { nameMap } from "../../names.js";
import { recordOf } from "../../routes.js";
import { dg, n2, ngayGio, nq } from "../../format.js";
import { __ } from "../../i18n.js";

// Kịch bản đang mở của lần tính gốc (FR-ADJ-006). Quyền tạo do máy chủ trả, không suy từ vai.
export default {
	name: "PriceScenario",
	components: { NcConfirm, NcName, RunDiff },
	props: { run: { type: String, required: true }, sc: { type: Object, default: null }, readOnly: Boolean },
	emits: ["changed"],
	setup(props, { emit }) {
		const all = ref(false);
		const asking = ref(false);
		const dlgError = ref("");
		const allowed = ref(false);
		const names = ref({});
		const { busy, note, work } = useWork();
		call("frappe.client.has_permission", { doctype: "NC Costing Run", docname: props.run, perm_type: "create" }).then((r) => (allowed.value = !!r.has_permission), () => {}); // không có quyền thì ẩn nút
		watch(() => props.sc, async (v) => v && (names.value = await nameMap("NC Technical Service", "service_name", v.changes.map((c) => c.technical_service))), { immediate: true });
		return {
			all, asking, dlgError, names, busy, note, recordOf, dg, n2, ngayGio, nq, __,
			FIELD: { utilization_rate: __("Hệ số sử dụng"), hospital_qty: __("Số phút hoặc định mức"), wastage_rate: __("Hao hụt %"), accumulation_rate: __("Tỷ lệ tích lũy %") },
			can: computed(() => !props.readOnly && (props.sc ? props.sc.can_create : allowed.value)),
			rows: computed(() => (all.value ? props.sc.rows : props.sc.rows.filter((r) => r.diff))),
			create: async () => {
				const r = await work(() => call("normcore.api.scenario.create_scenario", { run: props.run }));
				if (!r) return void (dlgError.value = note.value);
				asking.value = false;
				toast(__("Đã tạo kịch bản {0}", [r.name]));
				emit("changed");
			},
		};
	},
};
</script>
