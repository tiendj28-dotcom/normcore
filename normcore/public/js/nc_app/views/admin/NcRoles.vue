<template>
	<NcScreen :title="__('Vai trò và quyền')" :sub="__('Các vai bạn mở được và màn hình của từng vai.')" :read-only="readOnly">
		<section class="card" style="flex:1 1 560px">
			<h2>{{ __("Các vai bạn mở được") }}</h2>
			<div class="tw"><table class="t">
				<thead><tr><th>{{ __("Vai") }}</th><th>{{ __("Các màn hình") }}</th><th></th></tr></thead>
				<tbody><tr v-for="p in boot.personas" :key="p.key"><td><b>{{ __(p.label) }}</b> <span v-if="p.view_only" class="tag">{{ __("Chỉ xem") }}</span></td><td>{{ screens(p) }}</td><td><a class="b s" :href="'#' + p.home">{{ __("Mở") }}</a></td></tr>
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
import { SUB_LABEL } from "../../screens.js";

// Mục menu và các màn con của nó, không lặp.
const screens = (p) => [...new Set([...p.nav.map((n) => n[1]), ...Object.values(p.subnav || {}).flat().map((k) => SUB_LABEL[k] || k)])].map((x) => __(x)).join(", ");
// qt.vt: Role/DocPerm không đọc được bằng frappe.client với NC Admin, nên chỉ hiện vai của người dùng và liên kết trang quản trị.
export default { name: "NcRoles", components: { NcScreen }, props: { readOnly: Boolean }, setup: () => ({ boot: window.nc_boot.boot, screens, desk: deskUrlFromSlug, __ }) };
</script>
