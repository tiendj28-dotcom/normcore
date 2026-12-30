<template>
	<NcScreen :title="__('Vai trò và quyền')" :sub="__('Vai trò nào được xem, sửa, thêm, xóa loại dữ liệu nào.')" :state="state" :error="error" :read-only="readOnly" @retry="reload">
		<section class="card" style="flex:1 1 100%">
			<h2>{{ __("Ma trận quyền") }}</h2>
			<p class="mut">{{ __("X: xem · S: sửa · T: thêm · D: xóa. Bác sĩ soạn và trưởng khoa còn bị giới hạn theo khoa được gán. Các bước duyệt, khóa, ban hành có kiểm quyền riêng.") }}</p>
			<p v-if="!data.can_edit" class="note i">{{ __("Chỉ quản trị hệ thống sửa được ma trận. Muốn đổi việc của một người thì đổi vai trò ở màn Khoa, người dùng.") }}</p>
			<p v-if="note" class="note e pre" role="alert">{{ note }}</p>
			<div class="tbar"><label>{{ __("Tìm") }}<input v-model="q" type="search" :placeholder="__('Loại dữ liệu')" /></label>
				<label>{{ __("Vai trò") }}<select v-model="role"><option value="">{{ __("Tất cả") }}</option><option v-for="r in data.roles" :key="r" :value="r">{{ ROLE[r] || r }}</option></select></label></div>
			<div class="tw"><table class="t">
				<thead><tr><th>{{ __("Loại dữ liệu") }}</th><th v-for="r in roles" :key="r">{{ ROLE[r] || r }}</th><th v-if="edit"></th></tr></thead>
				<tbody>
					<tr v-for="d in rows" :key="d.doctype"><td><b>{{ d.label }}</b> <span v-if="d.custom" class="tag w">{{ __("Đã đổi") }}</span></td>
						<td v-for="r in roles" :key="r" class="nw"><template v-if="edit && role"><label v-for="(l, p) in P" :key="p"><input type="checkbox" :checked="d.cells[r].includes(p)" :disabled="busy || r === 'NC Auditor'" @change="set(d, r, p, $event)" /> {{ __(l) }}</label></template><template v-else>{{ d.cells[r].map((p) => K[p]).join(" ") || "—" }}</template></td>
						<td v-if="edit"><button v-if="d.custom" type="button" class="b s" :disabled="busy" @click="resetting = d">{{ __("Về mặc định") }}</button></td></tr>
				</tbody>
			</table></div>
			<p v-if="edit && !role" class="mut">{{ __("Chọn một vai trò để sửa quyền của vai đó.") }}</p>
		</section>
		<section class="card" style="flex:1 1 560px">
			<h2>{{ __("Các vai bạn mở được") }}</h2>
			<div class="tw"><table class="t">
				<thead><tr><th>{{ __("Vai") }}</th><th>{{ __("Các màn hình") }}</th><th></th></tr></thead>
				<tbody><tr v-for="p in boot.personas" :key="p.key"><td><b>{{ __(p.label) }}</b> <span v-if="p.view_only" class="tag">{{ __("Chỉ xem") }}</span></td><td>{{ screens(p) }}</td><td><a class="b s" :href="'#' + p.home">{{ __("Mở") }}</a></td></tr></tbody>
			</table></div>
		</section>
		<NcConfirm v-if="resetting" :title="__('Trả quyền về mặc định')" :ok-label="__('Về mặc định')" :identity="{ name: resetting.label, code: resetting.doctype }" :consequence="__('Mọi thay đổi quyền của loại dữ liệu này bị bỏ, cho tất cả vai trò.')" :busy="busy" :error="note" @close="resetting = null" @ok="reset" />
	</NcScreen>
</template>

<script>
import { computed, ref } from "vue";
import NcScreen from "../../components/NcScreen.vue";
import NcConfirm from "../../components/NcConfirm.vue";
import { call } from "../../api.js";
import { useLoad, useWork } from "../../load.js";
import { ROLE_LABEL } from "../../names.js";
import { __ } from "../../i18n.js";
import { SUB_LABEL } from "../../screens.js";

// Mục menu và các màn con của nó, không lặp.
const screens = (p) => [...new Set([...p.nav.map((n) => n[1]), ...Object.values(p.subnav || {}).flat().map((k) => SUB_LABEL[k] || k)])].map((x) => __(x)).join(", ");
// qt.vt (NORM-115 T61): nc_users.get_permission_matrix; sửa bằng set_permission, chỉ quản trị hệ thống như trước nay.
export default {
	name: "NcRoles",
	components: { NcScreen, NcConfirm },
	props: { readOnly: Boolean },
	setup(props) {
		const { state, data, error, reload, refresh } = useLoad(() => call("normcore.api.nc_users.get_permission_matrix"));
		const q = ref("");
		const role = ref("");
		const resetting = ref(null);
		const { busy, note, work } = useWork();
		const api = (m, args) => call("normcore.api.nc_users." + m, args);
		return {
			state, data, error, reload, q, role, resetting, busy, note, screens, boot: window.nc_boot.boot, ROLE: ROLE_LABEL, __,
			P: { read: "Xem", write: "Sửa", create: "Thêm", delete: "Xóa" }, K: { read: "X", write: "S", create: "T", delete: "D" },
			edit: computed(() => data.value.can_edit && !props.readOnly),
			roles: computed(() => (role.value ? [role.value] : data.value.roles)),
			rows: computed(() => data.value.rows.filter((r) => (r.label + " " + r.doctype).toLowerCase().includes(q.value.trim().toLowerCase()))),
			set: async (d, r, ptype, e) => {
				const value = e.target.checked ? 1 : 0;
				if (await work(() => api("set_permission", { doctype: d.doctype, role: r, ptype, value }), __("Đã đổi quyền: {0}", [d.label]))) await refresh();
				else e.target.checked = !value;
			},
			reset: async () => {
				if (!(await work(() => api("reset_permissions", { doctype: resetting.value.doctype }), __("Đã trả quyền về mặc định: {0}", [resetting.value.label])))) return;
				resetting.value = null;
				await refresh();
			},
		};
	},
};
</script>
