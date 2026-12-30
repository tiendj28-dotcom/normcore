<template>
	<NcScreen :title="__('Vai trò và quyền')" :sub="__('Các vai bạn đang có và màn hình đầu của từng vai.')" :read-only="readOnly">
		<section class="card" style="flex:1 1 560px">
			<h2>{{ __("Vai của bạn") }}</h2>
			<div class="tw"><table class="t">
				<thead><tr><th>{{ __("Vai") }}</th><th>{{ __("Các màn hình") }}</th><th></th></tr></thead>
				<tbody><tr v-for="p in boot.personas" :key="p.key"><td><b>{{ __(p.label) }}</b></td><td>{{ p.nav.map((n) => __(n[1])).join(", ") }}</td><td><a class="b s" :href="'#' + p.home">{{ __("Mở") }}</a></td></tr>
					<tr v-if="!boot.personas.length"><td colspan="3" class="mut">{{ __("Bạn chưa có vai nào.") }}</td></tr></tbody>
			</table></div>
			<p><a class="b" :href="desk('permission-manager')" target="_blank" rel="noopener">{{ __("Mở ma trận quyền trên trang quản trị") }}</a></p>
		</section>
	</NcScreen>
</template>

<script>
import NcScreen from "../../components/NcScreen.vue";
import { __ } from "../../i18n.js";
import { deskUrlFromSlug } from "../../desk.js";

// qt.vt: Role/DocPerm không đọc được bằng frappe.client với NC Admin, nên chỉ hiện vai của người dùng và liên kết trang quản trị.
export default { name: "NcRoles", components: { NcScreen }, props: { readOnly: Boolean }, setup: () => ({ boot: window.nc_boot.boot, desk: deskUrlFromSlug, __ }) };
</script>
