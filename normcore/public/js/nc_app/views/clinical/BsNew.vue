<template>
	<NcScreen :title="__('Soạn quy trình mới')" :sub="__('Chọn dịch vụ và khoa, rồi tạo bản nháp.')" :state="state" :error="error" :read-only="readOnly" @retry="reload">
		<section class="card" style="flex:1 1 520px">
			<NcPicker v-model="service" doctype="NC Technical Service" title-field="service_name" :filters="{ is_active: 1 }" :label="__('Dịch vụ')" />
			<label>{{ __("Khoa") }}
				<select v-model="department"><option value="">—</option><option v-for="d in departments" :key="d.name" :value="d.name">{{ d.department_name }} · {{ d.name }}</option></select>
			</label>
			<label>{{ __("Yêu cầu của bác sĩ (không bắt buộc)") }}<textarea v-model="request" rows="3"></textarea></label>
			<p v-if="existing" class="note">{{ __("Đã có quy trình cho cặp này") }}: <a :href="'#bs.soan/' + existing">{{ existing }}</a></p>
			<p v-if="err" class="note e" role="alert">{{ err }}</p>
		</section>
		<template #act>
			<p>{{ missing ? __("Còn thiếu: {0}.", [missing]) : __("Tạo bản nháp phiên bản mới với 8 phần cố định.") }}</p>
			<div class="bs"><button type="button" class="b p" :disabled="!!missing || busy || !!existing" @click="create">{{ __("Tạo bản nháp") }}</button></div>
		</template>
	</NcScreen>
</template>

<script>
import { computed, ref, watch } from "vue";
import NcScreen from "../../components/NcScreen.vue";
import NcPicker from "../../components/NcPicker.vue";
import { call, getList } from "../../api.js";
import { useLoad } from "../../load.js";
import { __ } from "../../i18n.js";

// bs.moi (SCR-DSK-008): chọn dịch vụ + khoa → procedure.find_existing, procedure.create_procedure. Nhờ AI soạn: chưa làm.
export default {
	name: "BsNew",
	components: { NcScreen, NcPicker },
	props: { arg: { type: String, default: "" }, readOnly: Boolean },
	setup(props) {
		const { state, data, error, reload } = useLoad(async () => ({
			services: await getList("NC Technical Service", { is_active: 1 }, ["name", "service_name"], { order_by: "service_name asc" }),
			departments: await getList("NC Department", null, ["name", "department_name"], { order_by: "department_name asc" }),
		}));
		const service = ref(props.arg || ""); // dịch vụ điền sẵn từ hash được tính là đã chọn (NORM-115 L7)
		const department = ref("");
		// Chỉ một khoa thì điền sẵn (G8).
		watch(data, (v) => v && v.departments.length === 1 && !department.value && (department.value = v.departments[0].name));
		const missing = computed(() => [!service.value && __("dịch vụ"), !department.value && __("khoa")].filter(Boolean).join(", "));
		const request = ref("");
		const existing = ref("");
		const err = ref("");
		const busy = ref(false);
		watch([service, department], async () => {
			existing.value = "";
			if (!service.value || !department.value) return;
			try {
				const r = await call("normcore.api.procedure.find_existing", { technical_service: service.value, department: department.value });
				existing.value = r.draft || r.published || "";
			} catch (e) {
				err.value = e.message;
			}
		});
		async function create() {
			busy.value = true;
			err.value = "";
			try {
				const r = await call("normcore.api.procedure.create_procedure", { technical_service: service.value, department: department.value, doctor_request: request.value || null });
				location.hash = "#bs.soan/" + encodeURIComponent(typeof r === "string" ? r : r.name);
			} catch (e) {
				err.value = e.message;
			} finally {
				busy.value = false;
			}
		}
		return { missing, state, error, reload, service, department, request, existing, err, busy, create, services: computed(() => (data.value ? data.value.services : [])), departments: computed(() => (data.value ? data.value.departments : [])), __ };
	},
};
</script>
