<template>
	<NcScreen :title="u && u.name ? u.full_name : __('Thêm người dùng')" :sub="u && u.name ? u.name : __('Tạo tài khoản đăng nhập và giao vai trò.')" :state="state" :error="error" :read-only="!!u && !canEdit" @retry="reload">
		<section v-if="u" class="card" style="flex:1 1 520px">
			<p v-if="!u.can_edit" class="note w">{{ __("Đây là tài khoản quản trị hệ thống, chỉ quản trị hệ thống sửa được.") }}</p>
			<div class="form-grid">
				<label v-if="!u.name">{{ __("Email đăng nhập") }} *<input v-model="f.email" type="email" autocomplete="off" /></label>
				<label>{{ __("Họ tên") }} *<input v-model="f.full_name" type="text" :disabled="!canEdit" /></label>
				<label v-if="!u.name">{{ __("Mật khẩu ban đầu") }} *<input v-model="f.password" type="password" autocomplete="new-password" /></label>
				<label v-if="u.name"><input v-model="f.enabled" type="checkbox" :disabled="!canEdit || u.is_self" /> {{ __("Được đăng nhập") }}</label>
			</div>
			<h2>{{ __("Vai trò") }}</h2>
			<div class="form-grid"><label v-for="r in u.all_roles" :key="r"><input v-model="f.roles" type="checkbox" :value="r" :disabled="!canEdit || (u.is_self && r === 'NC Admin')" /> {{ ROLE[r] || r }} <small class="mut">{{ r }}</small></label></div>
			<p v-if="f.roles.includes('NC Auditor') && f.roles.length > 1" class="note w">{{ __("Kiểm soát nội bộ nên đứng riêng: giao thêm vai khác thì người này sửa được dữ liệu của vai đó.") }}</p>
			<p v-if="!canEdit"><a class="b" :href="back">{{ __("Về danh sách") }}</a></p>
		</section>
		<section v-if="u && u.name" class="card" style="flex:1 1 360px">
			<h2>{{ __("Khoa được gán") }}</h2>
			<p class="mut">{{ __("Bác sĩ soạn và trưởng khoa chỉ sửa được dữ liệu của khoa được gán. Có hiệu lực ngay.") }}</p>
			<p v-if="note" class="note e pre" role="alert">{{ note }}</p>
			<ul class="ql"><li v-for="d in u.departments" :key="d.name">{{ d.title }} <button v-if="canEdit" type="button" class="b s" :disabled="busy" @click="unassign(d)">{{ __("Bỏ gán") }}</button></li></ul>
			<p v-if="!u.departments.length" class="mut">{{ __("Chưa gán khoa nào.") }}</p>
			<div v-if="canEdit" class="form-grid"><NcPicker v-model="dept" doctype="NC Department" title-field="department_name" :label="__('Thêm khoa')" /><div><button type="button" class="b" :disabled="busy || !dept" @click="assign">{{ __("Gán vào khoa") }}</button></div></div>
			<template v-if="canEdit">
				<h2>{{ __("Đặt lại mật khẩu") }}</h2>
				<label>{{ __("Mật khẩu mới") }}<input v-model="pw" type="password" autocomplete="new-password" /></label>
				<p v-if="pwNote" class="note e pre" role="alert">{{ pwNote }}</p>
				<button type="button" class="b" :disabled="pwBusy || !pw" @click="resetPw">{{ __("Đặt mật khẩu") }}</button>
				<p class="mut">{{ __("Người dùng bị thoát khỏi mọi thiết bị và đăng nhập lại bằng mật khẩu mới.") }}</p>
			</template>
		</section>
		<template v-if="u" #act>
			<p v-if="saveNote" class="note e pre" role="alert">{{ saveNote }}</p>
			<p>{{ lacking ? __("Cần nhập: {0}", [lacking]) : changed ? __("Có thay đổi chưa lưu.") : "" }}</p>
			<div class="bs"><a class="b" :href="back">{{ __("Về danh sách") }}</a><button type="button" class="b p" :disabled="saving || !!lacking || !changed" @click="save">{{ saving ? __("Đang lưu…") : __("Lưu") }}</button></div>
		</template>
	</NcScreen>
</template>

<script>
import { computed, reactive, ref } from "vue";
import NcScreen from "../../components/NcScreen.vue";
import NcPicker from "../../components/NcPicker.vue";
import { call } from "../../api.js";
import { ROLE_LABEL } from "../../names.js";
import { useLoad, useWork, toastNext } from "../../load.js";
import { __ } from "../../i18n.js";

// qt.nd/tk:<email> (UC-017 bước 3; NORM-115 T61): nc_users.get_user, save_user, reset_password; gán khoa qua api.access.
export default {
	name: "NcUserForm",
	components: { NcScreen, NcPicker },
	props: { arg: { type: String, default: "" }, back: { type: String, required: true }, readOnly: Boolean },
	setup(props) {
		const f = reactive({ email: "", full_name: "", password: "", enabled: true, roles: [] });
		const saved = ref("");
		const snap = () => JSON.stringify([f.full_name.trim(), !!f.enabled, [...f.roles].sort()]);
		const { state, data: u, error, reload, refresh } = useLoad(async () => {
			const r = await call("normcore.api.nc_users.get_user", { name: props.arg || null });
			Object.assign(f, { full_name: r.full_name || "", enabled: !!+r.enabled, roles: [...r.roles] });
			saved.value = r.name ? snap() : "";
			return r;
		});
		const s = useWork();
		const d = useWork();
		const p = useWork();
		const dept = ref("");
		const pw = ref("");
		return {
			state, u, error, reload, f, dept, pw, ROLE: ROLE_LABEL, __,
			saving: s.busy, saveNote: s.note, busy: d.busy, note: d.note, pwBusy: p.busy, pwNote: p.note,
			canEdit: computed(() => !props.readOnly && !!u.value && u.value.can_edit),
			changed: computed(() => snap() !== saved.value),
			lacking: computed(() => [!u.value.name && !f.email.trim() && __("email"), !f.full_name.trim() && __("họ tên"), !u.value.name && !f.password && __("mật khẩu")].filter(Boolean).join(", ")),
			save: () =>
				s.work(async () => {
					const r = await call("normcore.api.nc_users.save_user", { name: u.value.name, email: f.email.trim(), full_name: f.full_name.trim(), enabled: f.enabled ? 1 : 0, roles: f.roles, new_password: u.value.name ? null : f.password });
					f.password = "";
					if (u.value.name) return void (await refresh());
					toastNext(__("Đã tạo người dùng {0}", [r.name]));
					location.hash = props.back + encodeURIComponent(r.name);
				}, u.value && u.value.name ? __("Đã lưu {0}", [props.arg]) : ""),
			resetPw: () => p.work(async () => (await call("normcore.api.nc_users.reset_password", { name: props.arg, new_password: pw.value }), (pw.value = "")), __("Đã đặt mật khẩu mới cho {0}", [props.arg])),
			assign: () => d.work(async () => (await call("normcore.api.access.assign_department", { user: props.arg, department: dept.value }), (dept.value = ""), await refresh()), __("Đã gán khoa")),
			unassign: (x) => d.work(async () => (await call("normcore.api.access.unassign_department", { user: props.arg, department: x.name }), await refresh()), __("Đã bỏ gán {0}", [x.title])),
		};
	},
};
</script>
