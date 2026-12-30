<template>
	<NcScreen :title="__('Tham số vận hành')" :sub="__('Cài đặt chung của Normcore.')" :state="state" :error="error" :read-only="readOnly" @retry="reload">
		<section class="card" style="flex:1 1 560px">
			<dl class="kv">
				<div v-for="f in fields" :key="f[0]"><dt>{{ f[1] }}</dt><dd>{{ f[2] }}</dd></div>
			</dl>
			<p class="mut sm"><a :href="desk('nc-settings')" target="_blank" rel="noopener">{{ readOnly ? __("Xem trên Desk") : __("Sửa trên Desk") }}</a></p>
		</section>
	</NcScreen>
</template>

<script>
import { computed } from "vue";
import NcScreen from "../../components/NcScreen.vue";
import { getDoc } from "../../api.js";
import { useLoad } from "../../load.js";
import { __ } from "../../i18n.js";
import { deskUrlFromSlug } from "../../desk.js";

// qt.ts (SCR-DSK-031): đọc NC Settings (DocType đơn); sửa ở Desk (ASM-NORM114-04).
export default {
	name: "NcSettings",
	components: { NcScreen },
	props: { readOnly: Boolean },
	setup() {
		const { state, data, error, reload } = useLoad(() => getDoc("NC Settings", "NC Settings"));
		const skip = new Set(["name", "owner", "creation", "modified", "modified_by", "docstatus", "idx", "doctype"]);
		const fields = computed(() => (data.value ? Object.entries(data.value).filter(([k, v]) => !skip.has(k) && v !== null && v !== "" && typeof v !== "object").map(([k, v]) => [k, k, String(v)]) : []));
		return { state, error, reload, fields, desk: deskUrlFromSlug, __ };
	},
};
</script>
