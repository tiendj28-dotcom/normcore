<template>
	<NcScreen :title="__('Người dùng')" :sub="__('Tài khoản đăng nhập, vai trò và khoa được gán.')" :state="state" :error="error" :read-only="readOnly" @retry="reload">
		<section class="card" style="flex:1 1 640px">
			<div class="tbar">
				<label>{{ __("Tìm") }}<input :value="txt" type="search" :placeholder="__('Họ tên hoặc email')" @input="onSearch" /></label>
				<label>{{ __("Vai trò") }}<select v-model="role"><option value="">{{ __("Tất cả") }}</option><option v-for="r in (data && data.roles) || []" :key="r" :value="r">{{ ROLE[r] || r }}</option></select></label>
				<label>{{ __("Trạng thái") }}<select v-model="enabled"><option value="">{{ __("Tất cả") }}</option><option value="1">{{ __("Đang dùng") }}</option><option value="0">{{ __("Đã khóa") }}</option></select></label>
			</div>
			<div v-if="!readOnly" class="bs"><a class="b p" href="#qt.nd/tk:+">{{ __("Thêm người dùng") }}</a></div>
			<div class="tw"><table class="t">
				<thead><tr><th>{{ __("Người dùng") }}</th><th>{{ __("Vai trò") }}</th><th>{{ __("Khoa") }}</th><th>{{ __("Hoạt động gần nhất") }}</th><th>{{ __("Trạng thái") }}</th><th></th></tr></thead>
				<tbody>
					<tr v-for="u in data.rows" :key="u.name"><td><NcName :name="u.full_name" :code="u.name" /></td><td>{{ u.roles.map((r) => ROLE[r] || r).join(", ") || "—" }}</td><td>{{ u.departments.map((d) => depts[d] || d).join(", ") || "—" }}</td><td>{{ ngayGio(u.last_active) }}</td><td><span class="tag" :class="u.enabled ? 'p' : ''">{{ u.enabled ? __("Đang dùng") : __("Đã khóa") }}</span></td>
						<td><a class="b s" :href="'#qt.nd/tk:' + encodeURIComponent(u.name)">{{ readOnly ? __("Xem") : __("Mở") }}</a></td></tr>
					<tr v-if="!data.rows.length"><td colspan="6" class="mut">{{ __("Không có người dùng nào khớp.") }}</td></tr>
				</tbody>
			</table></div>
			<NcPager :start="start" :total="data.total" @go="start = $event" />
		</section>
	</NcScreen>
</template>

<script>
import { ref, watch } from "vue";
import NcScreen from "../../components/NcScreen.vue";
import NcName from "../../components/NcName.vue";
import NcPager from "../../components/NcPager.vue";
import { call } from "../../api.js";
import { useLoad } from "../../load.js";
import { ROLE_LABEL, nameMap } from "../../names.js";
import { ngayGio } from "../../format.js";
import { __ } from "../../i18n.js";

// qt.nd/tk: (UC-017 bước 3; NORM-115 T61): nc_users.list_users, chỉ NC Admin.
export default {
	name: "NcUsers",
	components: { NcScreen, NcName, NcPager },
	props: { readOnly: Boolean },
	setup() {
		const txt = ref("");
		const applied = ref("");
		const role = ref("");
		const enabled = ref("");
		const start = ref(0);
		const depts = ref({});
		let timer = 0;
		const { state, data, error, reload, refresh } = useLoad(async () => {
			const r = await call("normcore.api.nc_users.list_users", { txt: applied.value, role: role.value || null, enabled: enabled.value, start: start.value });
			depts.value = await nameMap("NC Department", "department_name", r.rows.flatMap((u) => u.departments));
			return r;
		});
		watch([applied, role, enabled], () => (start.value ? (start.value = 0) : refresh()));
		watch(start, () => refresh());
		return {
			state, data, error, reload, txt, role, enabled, start, depts, ROLE: ROLE_LABEL, ngayGio, __,
			onSearch: (e) => {
				txt.value = e.target.value;
				clearTimeout(timer);
				timer = setTimeout(() => (applied.value = txt.value), 300);
			},
		};
	},
};
</script>
