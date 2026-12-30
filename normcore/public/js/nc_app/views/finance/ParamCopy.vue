<template>
	<section v-if="canCreate" class="card" style="flex:1 1 640px">
		<h2>{{ __("Nhân bản") }}</h2>
		<p class="mut">{{ __("Tạo bộ tham số mới giống bộ này để sửa tiếp. Dùng khi bộ này đã nằm trong lần tính đã khóa.") }}</p>
		<p v-if="note" class="note e pre" role="alert">{{ note }}</p>
		<button type="button" class="b" :disabled="busy" @click="copy">{{ __("Nhân bản bộ tham số") }}</button>
	</section>
</template>

<script>
import { call } from "../../api.js";
import { useWork, toastNext } from "../../load.js";
import { __ } from "../../i18n.js";

// Dưới form bộ tham số (FR-RES-011): hàm `duplicate` của controller, cùng quyền với Desk.
export default {
	name: "ParamCopy",
	props: { name: { type: String, required: true } },
	setup(props) {
		const { busy, note, work } = useWork();
		const boot = window.nc_boot.boot;
		return {
			busy, note, __,
			canCreate: !boot.read_only && boot.personas.some((p) => ["tc", "qt"].includes(p.key) && !p.view_only),
			copy: () =>
				work(async () => {
					const name = await call("run_doc_method", { dt: "NC Costing Parameter Set", dn: props.name, method: "duplicate" });
					toastNext(__("Đã nhân bản thành {0}", [name]));
					location.hash = location.hash.split("/")[0] + "/" + (location.hash.includes("/ts:") ? "ts:" : "") + encodeURIComponent(name);
				}),
		};
	},
};
</script>
