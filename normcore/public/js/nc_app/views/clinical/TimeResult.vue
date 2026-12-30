<template>
	<NcReport report="NC Time Study Result" :title="__('Kết quả bấm giờ')" :sub="__('Nhập dịch vụ và khoa để xem trung vị số phút từng bước.')" :fields="fields" :read-only="readOnly">
		<template #extra>
			<div v-if="!readOnly" class="card" style="margin-top:12px">
				<h2>{{ __("Áp vào bộ định mức") }}</h2>
				<p class="mut sm">{{ __("Chỉ áp được vào bộ định mức Nháp. Chưa đủ số ca thì cần xác nhận.") }}</p>
				<NcPicker v-model="normSet" doctype="NC Norm Set" :filters="{ status: 'Nháp' }" :label="__('Bộ định mức')" />
				<label><input v-model="confirm" type="checkbox" /> {{ __("Xác nhận áp dù chưa đủ số ca") }}</label>
				<p v-if="err" class="note e" role="alert">{{ err }}</p>
				<button type="button" class="b p" :disabled="!normSet || busy" @click="apply">{{ __("Áp vào định mức") }}</button>
			</div>
		</template>
	</NcReport>
</template>

<script>
import { ref } from "vue";
import NcReport from "../../components/NcReport.vue";
import NcPicker from "../../components/NcPicker.vue";
import { call } from "../../api.js";
import { toast } from "../../load.js";
import { __ } from "../../i18n.js";

// dd.kq, bs.kq, tk.kq, tv.bg (SCR-DSK-016): báo cáo + Áp vào định mức → time_study.apply_to_norm_set (server kiểm quyền ghi).
export default {
	name: "TimeResult",
	components: { NcReport, NcPicker },
	props: { readOnly: Boolean },
	setup() {
		const normSet = ref("");
		const confirm = ref(false);
		const err = ref("");
		const busy = ref(false);
		async function apply() {
			busy.value = true;
			err.value = "";
			try {
				await call("normcore.api.time_study.apply_to_norm_set", { norm_set: normSet.value, confirm: confirm.value ? 1 : 0 });
				toast(__("Đã áp kết quả bấm giờ vào {0}", [normSet.value]));
			} catch (e) {
				err.value = e.message;
			} finally {
				busy.value = false;
			}
		}
		return { normSet, confirm, err, busy, apply, fields: [["technical_service", "Dịch vụ", "text", { doctype: "NC Technical Service", titleField: "service_name" }], ["department", "Khoa", "text", { doctype: "NC Department", titleField: "department_name" }]], __ };
	},
};
</script>
