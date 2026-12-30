<template>
	<NcReport report="NC Time Study Result" :title="__('Kết quả bấm giờ')" :sub="__('Nhập dịch vụ và khoa để xem trung vị số phút từng bước.')" :fields="fields" :preset="preset" :read-only="readOnly">
		<template #extra="p">
			<div v-if="!readOnly" class="card" style="margin-top:12px">
				<h2>{{ __("Áp vào bộ định mức") }}</h2>
				<p class="mut sm">{{ __("Chỉ áp được vào bộ định mức Nháp cùng dịch vụ, khoa. Số phút của dòng khớp được thay, căn cứ đổi thành khảo sát bấm giờ.") }}</p>
				<NcPicker v-model="normSet" :fetcher="(txt) => sets(txt, p.values || preset)" :title="title" :label="__('Bộ định mức')" @picked="title = $event.title" />
				<p v-if="none" class="mut">{{ __("Chưa có bộ định mức Nháp nào cho dịch vụ, khoa và quy trình này.") }}</p>
				<p v-if="note" class="note e pre" role="alert">{{ note }}</p>
				<div v-if="done" class="note i" role="status"><p>{{ __("Đã cập nhật {0} dòng: {1}", [done.updated.length, done.updated.join(", ") || "—"]) }}</p>
					<template v-if="done.unmatched.length"><p>{{ __("Không có dòng định mức khớp") }}:</p><ul><li v-for="(u, i) in done.unmatched" :key="i">{{ u.step_id }} · {{ u.resource }}</li></ul></template>
					<a class="b s" :href="recordOf('NC Norm Set', done.name)">{{ __("Mở bộ định mức") }}</a></div>
				<div class="bs"><button type="button" class="b p" :disabled="!normSet || busy" @click="apply(0)">{{ __("Áp vào định mức") }}</button>
					<a class="b" :href="'#dd.phieu/+' + pack({ technical_service: (p.values || preset).technical_service, department: (p.values || preset).department })">{{ __("Lập phiếu bấm giờ mới") }}</a></div>
			</div>
			<NcConfirm v-if="ask" :title="__('Chưa đủ số ca')" :ok-label="__('Vẫn áp')" :identity="{ name: title, code: normSet }" :consequence="__('Mới có {0} ca, ít hơn mức tối thiểu {1}. Vẫn áp trung vị vào bộ định mức? Số phút của dòng khớp bị thay.', [ask.n_cases, ask.min_cases])" :busy="busy" :error="note" @close="ask = null" @ok="apply(1)" />
		</template>
	</NcReport>
</template>

<script>
import { ref, watch } from "vue";
import NcReport from "../../components/NcReport.vue";
import NcPicker from "../../components/NcPicker.vue";
import NcConfirm from "../../components/NcConfirm.vue";
import { call, getList } from "../../api.js";
import { useWork } from "../../load.js";
import { withNames } from "../../names.js";
import { recordOf } from "../../routes.js";
import { packArg, readArg } from "./clinical.js";
import { __ } from "../../i18n.js";

// dd.kq, bs.kq, tk.kq, tv.bg (SCR-DSK-016): báo cáo + Áp vào định mức → time_study.apply_to_norm_set (server kiểm quyền ghi).
// Địa chỉ: #màn/<technical_service=…&department=…&procedure=…&norm_set=…> điền sẵn bộ lọc và bộ định mức.
export default {
	name: "TimeResult",
	components: { NcReport, NcPicker, NcConfirm },
	props: { readOnly: Boolean, arg: { type: String, default: "" } },
	setup(props) {
		const { norm_set: wanted, ...preset } = readArg(props.arg);
		const normSet = ref(wanted || "");
		const title = ref("");
		const none = ref(false);
		const ask = ref(null);
		const done = ref(null);
		const { busy, note, work } = useWork();
		watch(normSet, () => ((done.value = null), (note.value = "")));
		// Chỉ bộ Nháp khớp dịch vụ, khoa, quy trình đang xem.
		async function sets(txt, on) {
			const filters = { status: "Nháp" };
			for (const k of ["technical_service", "department", "procedure"]) if (on[k]) filters[k] = on[k];
			const rows = await getList("NC Norm Set", filters, ["name", "technical_service", "department", "version_no", "test_system"], { order_by: "modified desc", limit_page_length: 200 });
			none.value = !rows.length;
			const t = txt.toLowerCase();
			return (await withNames(rows, ["technical_service", "department"]))
				.map((r) => ({ name: r.name, title: [r.technical_service_label, r.department_label, r.test_system, "v" + r.version_no].filter(Boolean).join(" · ") }))
				.filter((r) => !t || (r.name + " " + r.title).toLowerCase().includes(t))
				.slice(0, 20);
		}
		const apply = (confirm) =>
			work(async () => {
				const r = await call("normcore.api.time_study.apply_to_norm_set", { norm_set: normSet.value, confirm });
				ask.value = r.needs_confirm ? r : null;
				done.value = r.applied ? { ...r, name: normSet.value } : null;
			});
		return {
			normSet, title, none, ask, done, note, busy, preset, sets, apply, recordOf, pack: packArg, __,
			fields: [
				["technical_service", "Dịch vụ", "text", { doctype: "NC Technical Service", titleField: "service_name" }],
				["department", "Khoa", "text", { doctype: "NC Department", titleField: "department_name" }],
				["procedure", "Phiên bản quy trình", "text", { doctype: "NC Clinical Procedure", filters: (v) => Object.fromEntries(["technical_service", "department"].filter((k) => v[k]).map((k) => [k, v[k]])) }],
			],
		};
	},
};
</script>
