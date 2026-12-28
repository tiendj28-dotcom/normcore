<template>
	<NcScreen :title="p ? title : __('Trình soạn quy trình')" :sub="sub" :state="state" :error="error" :read-only="readOnly || (!!p && !p.can_edit)" @retry="reload">
		<section v-if="!arg" class="card" style="flex:1 1 560px">
			<p>{{ __("Chọn một quy trình ở danh sách.") }} <a href="#bs.ds">{{ __("Xem danh sách quy trình") }}</a></p>
		</section>
		<template v-else-if="p">
			<section class="card" style="flex:2 1 560px">
				<p v-if="note" class="note e" role="alert">{{ note }}</p>
				<div v-for="s in textSections" :key="s.key">
					<h2>{{ s.title }}</h2>
					<textarea v-if="p.can_edit && !readOnly" v-model="draft[s.key]" rows="3" :aria-label="s.title"></textarea>
					<p v-else class="pre">{{ s.value || "—" }}</p>
				</div>
				<div v-if="p.can_edit && !readOnly"><button type="button" class="b" :disabled="busy" @click="saveText">{{ __("Lưu các phần") }}</button></div>
				<h2>{{ __("Các bước tiến hành") }}</h2>
				<table class="t">
					<thead><tr><th>{{ __("Mã") }}</th><th>{{ __("Giai đoạn") }}</th><th>{{ __("Tên bước") }}</th><th>{{ __("Mô tả") }}</th><th></th></tr></thead>
					<tbody>
						<tr v-for="st in p.steps" :key="st.step_id"><td>{{ st.step_id }}</td><td>{{ st.phase }}</td><td>{{ st.step_title }}</td><td>{{ st.description }}</td>
							<td><button v-if="p.can_edit && !readOnly" type="button" class="b" :disabled="busy" @click="delStep(st)">{{ __("Xóa") }}</button></td></tr>
						<tr v-if="!p.steps.length"><td colspan="5" class="mut">{{ __("Chưa có bước nào.") }}</td></tr>
					</tbody>
				</table>
				<form v-if="p.can_edit && !readOnly" class="seg" @submit.prevent="addStep">
					<label>{{ __("Giai đoạn") }} <select v-model="nstep.phase"><option v-for="ph in PHASES" :key="ph" :value="ph">{{ ph }}</option></select></label>
					<label>{{ __("Tên bước") }} <input v-model="nstep.title" type="text" /></label>
					<label>{{ __("Mô tả") }} <input v-model="nstep.desc" type="text" /></label>
					<button type="submit" class="b" :disabled="busy || !nstep.title.trim() || !nstep.desc.trim()">{{ __("Thêm bước") }}</button>
				</form>
			</section>
			<section class="card" style="flex:1 1 280px">
				<h2>{{ __("Trạng thái") }}</h2>
				<p><span class="tag" :class="p.workflow_state === 'Đã ban hành' ? 'p' : ''">{{ p.workflow_state }}</span> · v{{ p.version_no }}</p>
				<p class="mut">{{ p.name }}</p>
				<p v-if="p.doctor_request" class="mut">{{ __("Yêu cầu") }}: {{ p.doctor_request }}</p>
			</section>
		</template>
		<template #act>
			<p>{{ p && p.can_edit ? __("Gửi trưởng khoa khi đã đủ các bước.") : __("Quy trình không còn sửa được.") }}</p>
			<div class="bs"><button type="button" class="b p" :disabled="busy || !p || !p.can_edit" @click="submit">{{ __("Gửi trưởng khoa") }}</button></div>
		</template>
	</NcScreen>
</template>

<script>
import { computed, reactive, ref, watch } from "vue";
import NcScreen from "../../components/NcScreen.vue";
import { call } from "../../api.js";
import { useLoad, toast } from "../../load.js";
import { __ } from "../../i18n.js";

const PHASES = ["Chuẩn bị", "Thực hiện", "Theo dõi", "Kết thúc"];

// bs.soan (SCR-DSK-009), mức tối thiểu: lưu 7 phần, thêm/xóa bước, Gửi trưởng khoa. Nguồn lực, trích dẫn, AI: chưa làm.
export default {
	name: "BsDraft",
	components: { NcScreen },
	props: { arg: { type: String, default: "" }, readOnly: Boolean },
	setup(props) {
		const { state, data, error, reload } = useLoad(() => (props.arg ? call("normcore.api.procedure.get_procedure", { name: props.arg }) : Promise.resolve(null)));
		const draft = reactive({});
		const p = computed(() => (props.arg ? data.value : null));
		watch(p, (v) => v && v.sections.forEach((s) => s.key !== "steps" && (draft[s.key] = s.value || "")), { immediate: true });
		const busy = ref(false);
		const note = ref("");
		const nstep = reactive({ phase: "Thực hiện", title: "", desc: "" });
		async function run(fn, done) {
			busy.value = true;
			note.value = "";
			try {
				await fn();
				if (done) toast(done);
				await reload();
			} catch (e) {
				note.value = e.message;
			} finally {
				busy.value = false;
			}
		}
		const proc = () => props.arg;
		return {
			state, error, reload, p, draft, busy, note, nstep, PHASES,
			textSections: computed(() => (p.value ? p.value.sections.filter((s) => s.key !== "steps") : [])),
			title: computed(() => (p.value ? p.value.name : "")),
			sub: computed(() => (p.value ? p.value.workflow_state : "")),
			saveText: () => run(() => call("normcore.api.procedure.save_sections", { procedure: proc(), sections: { ...draft } }), __("Đã lưu các phần")),
			addStep: () => run(async () => {
				await call("normcore.api.procedure.add_step", { procedure: proc(), phase: nstep.phase, step_title: nstep.title, description: nstep.desc });
				nstep.title = nstep.desc = "";
			}, __("Đã thêm bước")),
			delStep: (st) => run(() => call("normcore.api.procedure.delete_step", { procedure: proc(), step_id: st.step_id }), __("Đã xóa bước {0}", [st.step_id])),
			submit: () => run(() => call("normcore.api.procedure_workflow.apply_action", { procedure: proc(), action: "Gửi duyệt" }), __("Đã gửi trưởng khoa")),
			__,
		};
	},
};
</script>
