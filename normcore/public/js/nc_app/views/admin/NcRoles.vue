<template>
	<NcScreen :title="__('Vai trò và quyền')" :sub="__('Vai trò Normcore của bạn và các vai mở được trên /nc. Ma trận quyền sửa ở Desk.')" :read-only="readOnly">
		<section class="card" style="flex:1 1 560px">
			<h2>{{ __("Vai trò NC của bạn") }}</h2>
			<p><span v-for="r in boot.roles" :key="r" class="tag t" style="margin-right:6px">{{ r }}</span><span v-if="!boot.roles.length" class="mut">{{ __("Không có vai trò NC nào.") }}</span></p>
			<h2>{{ __("Vai mở được trên /nc") }}</h2>
			<table class="t"><tbody><tr v-for="p in boot.personas" :key="p.key"><td>{{ p.label }}</td><td><a :href="'#' + p.home">#{{ p.home }}</a></td></tr></tbody></table>
			<p class="mut sm"><a :href="desk('permission-manager')" target="_blank" rel="noopener">{{ __("Mở quản lý quyền trên Desk") }}</a></p>
		</section>
	</NcScreen>
</template>

<script>
import NcScreen from "../../components/NcScreen.vue";
import { __ } from "../../i18n.js";
import { deskUrlFromSlug } from "../../desk.js";

// qt.vt: vai trò Role/DocPerm không đọc được bằng frappe.client với NC Admin, nên chỉ hiện vai của người dùng và liên kết Desk.
export default { name: "NcRoles", components: { NcScreen }, props: { readOnly: Boolean }, setup: () => ({ boot: window.nc_boot.boot, desk: deskUrlFromSlug, __ }) };
</script>
