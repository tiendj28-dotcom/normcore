<template>
	<section class="card" style="flex:1 1 640px">
		<h2>{{ __("Người dùng của khoa") }}</h2>
		<p class="mut">{{ __("Bác sĩ soạn và trưởng khoa chỉ sửa được dữ liệu của khoa được gán. Có hiệu lực ngay.") }}</p>
		<p v-if="note" class="note e" role="alert">{{ note }}</p>
		<div class="tw"><table class="t">
			<thead><tr><th>{{ __("Người dùng") }}</th><th></th></tr></thead>
			<tbody>
				<tr v-for="u in users" :key="u.name"><td><NcName :name="u.full_name" :code="u.name" /></td><td><button v-if="!readOnly" type="button" class="b s" :disabled="busy" @click="((removing = u), (dlgError = ''))">{{ __("Bỏ gán") }}</button></td></tr>
				<tr v-if="!users.length"><td colspan="2" class="mut">{{ __("Chưa gán người dùng nào vào khoa này.") }}</td></tr>
			</tbody>
		</table></div>
		<div v-if="!readOnly" class="form-grid">
			<NcPicker v-model="user" :fetcher="find" :title="userName" :label="__('Thêm người dùng')" @picked="userName = $event.title" />
			<div><button type="button" class="b" :disabled="busy || !user" @click="assign">{{ __("Gán vào khoa") }}</button></div>
		</div>
		<NcConfirm v-if="removing" :title="__('Bỏ gán khoa')" :ok-label="__('Bỏ gán')" :identity="{ name: removing.full_name, code: removing.name }" :consequence="__('Người này không còn sửa được dữ liệu của khoa {0}.', [name])" :busy="busy" :error="dlgError" @close="removing = null" @ok="unassign" />
	</section>
</template>

<script>
import { onMounted, ref } from "vue";
import NcConfirm from "../../components/NcConfirm.vue";
import NcName from "../../components/NcName.vue";
import NcPicker from "../../components/NcPicker.vue";
import { call } from "../../api.js";
import { toast } from "../../load.js";
import { __ } from "../../i18n.js";

// Dưới form khoa (qt.nd; FR-ACC-006, NORM-115 T14): gán và bỏ gán người dùng bằng normcore.api.access.
export default {
	name: "DeptUsers",
	components: { NcConfirm, NcName, NcPicker },
	props: { name: { type: String, required: true }, readOnly: Boolean },
	setup(props) {
		const users = ref([]);
		const user = ref("");
		const userName = ref("");
		const removing = ref(null);
		const note = ref("");
		const dlgError = ref("");
		const busy = ref(false);
		async function run(fn, target = note) {
			busy.value = true;
			target.value = "";
			try {
				await fn();
				users.value = await call("normcore.api.nc_form.department_users", { department: props.name });
				return true;
			} catch (e) {
				target.value = e.message;
				return false;
			} finally {
				busy.value = false;
			}
		}
		onMounted(() => run(async () => {}));
		return {
			users, user, userName, removing, note, dlgError, busy, __,
			find: async (txt) => (await call("normcore.api.nc_form.search_users", { txt })).map((u) => ({ name: u.name, title: u.full_name })),
			assign: () =>
				run(async () => {
					await call("normcore.api.access.assign_department", { user: user.value, department: props.name });
					toast(__("Đã gán {0} vào khoa", [userName.value || user.value]));
					user.value = userName.value = "";
				}),
			unassign: async () => {
				const u = removing.value;
				if (await run(() => call("normcore.api.access.unassign_department", { user: u.name, department: props.name }), dlgError)) {
					removing.value = null;
					toast(__("Đã bỏ gán {0}", [u.full_name || u.name]));
				}
			},
		};
	},
};
</script>
