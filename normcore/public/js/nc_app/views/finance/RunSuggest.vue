<template><span hidden></span></template>

<script>
import { reactive, watch } from "vue";
import { call } from "../../api.js";
import { nq } from "../../format.js";
import { __ } from "../../i18n.js";

const found = reactive({ ready: false, group: "", fixed_pct: false, surgery_state_pct: null, oncall_factor: null });
const n6 = (v) => Number(v).toFixed(6).replace(".", ",");
const NO_GROUP = () => __("Chưa khai nhóm tự chủ tài chính ở Tham số vận hành nên chưa có số đề xuất.");
// Câu dưới hai ô phụ cấp của form lần tính (YC-18); số do máy chủ tính.
const RUN_NOTES = {
	surgery_state_pct: () => (!found.ready ? "" : !found.group ? NO_GROUP() : found.fixed_pct ? __("{0}: cố định 0%.", [found.group]) : __("Đề xuất {0}% theo số kế toán đang chọn.", [nq(found.surgery_state_pct)])),
	oncall_factor: () => (!found.ready ? "" : !found.group ? NO_GROUP() : found.oncall_factor == null ? __("Chưa đủ dữ liệu để đề xuất: cần năm tài chính, ngày tính giá và bộ mức nhà nước phủ hết năm.") : __("Đề xuất {0} theo ngày tính giá đang chọn.", [n6(found.oncall_factor)])),
};
// Theo dõi các ô quyết định số đề xuất rồi hỏi lại máy chủ; không hiện gì ở chỗ của mình.
export default {
	name: "RunSuggest",
	inheritAttrs: false,
	onNew: true, // hiện cả khi thêm mới
	notes: RUN_NOTES,
	props: { live: { type: Object, required: true } },
	setup(props) {
		let token = 0;
		found.ready = false;
		watch(() => [props.live.costing_date, props.live.fiscal_year, props.live.accounting_import], async ([costing_date, fiscal_year, accounting_import]) => {
			const my = ++token;
			const r = await call("normcore.api.allowance.suggest_run_inputs", { costing_date, fiscal_year, accounting_import }).catch(() => null);
			if (my !== token) return;
			if (r) Object.assign(found, r, { ready: true });
			else found.ready = false;
		}, { immediate: true });
	},
};
</script>
