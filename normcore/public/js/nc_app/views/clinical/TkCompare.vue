<template>
	<NcScreen :title="__('So sánh phiên bản')" :sub="__('Chọn hai phiên bản cùng một quy trình để xem khác biệt.')" read-only>
		<section class="card" style="flex:1 1 100%">
			<div class="tbar"><NcPicker v-model="proc" :fetcher="find" :title="title" :label="__('Quy trình')" @picked="title = $event.title" /></div>
			<p v-if="!proc" class="mut">{{ __("Chọn một quy trình để thấy các phiên bản của nó.") }}</p>
		</section>
		<VersionDiff v-if="proc" :key="proc" :procedure="proc" :base="proc === b0 ? b0 : ''" :target="proc === b0 ? t0 : proc" />
	</NcScreen>
</template>

<script>
import { ref } from "vue";
import NcScreen from "../../components/NcScreen.vue";
import NcPicker from "../../components/NcPicker.vue";
import VersionDiff from "../../components/VersionDiff.vue";
import { call } from "../../api.js";
import { __ } from "../../i18n.js";

// tk.ss (SCR-DSK-011): chọn quy trình theo tên dịch vụ rồi so hai phiên bản. Tham số #tk.ss/<gốc>/<so>.
export default {
	name: "TkCompare",
	components: { NcScreen, NcPicker, VersionDiff },
	props: { arg: { type: String, default: "" } },
	setup(props) {
		const [b0 = "", t0 = ""] = props.arg.split("/");
		return {
			b0, t0, proc: ref(b0), title: ref(""), __,
			find: async (search) => (await call("normcore.api.procedure_hub.get_procedures", { search })).rows.slice(0, 20).map((r) => ({ name: r.name, title: [r.service_name, r.department_name, "v" + r.version_no].join(" · ") })),
		};
	},
};
</script>
