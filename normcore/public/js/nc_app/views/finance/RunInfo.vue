<template>
	<details class="card" style="margin:12px 0" :open="open">
		<summary>{{ __("Đầu vào của lần tính") }}</summary>
		<p v-if="note" class="note e pre" role="alert">{{ note }}</p>
		<p v-if="!d && !note" class="mut" role="status">{{ __("Đang tải…") }}</p>
		<dl v-if="d" class="kv">
			<div v-for="r in rows" :key="r[0]"><dt>{{ r[0] }}</dt><dd><a v-if="r[2]" :href="r[2]">{{ r[1] }}</a><template v-else>{{ r[1] }}</template></dd></div>
			<div v-if="d.snapshot_hash"><dt>{{ __("Mã kiểm của số liệu đã khóa") }}</dt><dd class="sm" style="word-break:break-all">{{ d.snapshot_hash }}</dd></div>
			<div v-if="d.snapshot_file"><dt>{{ __("Tệp số liệu đã khóa") }}</dt><dd><a :href="d.snapshot_file" target="_blank" rel="noopener">{{ __("Tải tệp") }}</a></dd></div>
		</dl>
	</details>
	<div v-if="d && ['Đã tính', 'Đã khóa'].includes(d.status) && alloc.length" class="note w"><strong>{{ __("Cảnh báo phân bổ") }}</strong><ul><li v-for="(w, i) in alloc" :key="i">{{ w }}</li></ul></div>
</template>

<script>
import { computed, ref, watch } from "vue";
import { getDoc } from "../../api.js";
import { useWork } from "../../load.js";
import { nameMap } from "../../names.js";
import { recordOf } from "../../routes.js";
import { n2, ngay } from "../../format.js";
import { __ } from "../../i18n.js";

const n6 = (v) => (v == null ? "—" : Number(v).toFixed(6).replace(".", ","));
// Đầu vào và cảnh báo phân bổ của một lần tính ở mọi trạng thái (NORM-115 T62). `stamp` đổi thì nạp lại.
export default {
	name: "RunInfo",
	props: { name: { type: String, required: true }, stamp: { type: String, default: "" }, open: Boolean },
	setup(props) {
		const { note, work } = useWork();
		const d = ref(null);
		const names = ref({});
		watch(() => [props.name, props.stamp], ([name], old) => {
			if (!old || old[0] !== name) d.value = null;
			work(async () => {
				const doc = await getDoc("NC Costing Run", name);
				const [ps, pc, rs, dep, svc] = await Promise.all([
					nameMap("NC Costing Parameter Set", "title", [doc.parameter_set]),
					nameMap("NC Price Category", "category_name", [doc.price_category]),
					nameMap("NC Allowance Rate Set", "title", [doc.state_rate_set, doc.hospital_rate_set]),
					nameMap("NC Department", "department_name", (doc.scope_departments || []).map((r) => r.department)),
					nameMap("NC Technical Service", "service_name", (doc.scope_services || []).map((r) => r.technical_service)),
				]);
				if (name !== props.name) return;
				names.value = { ...ps, ...pc, ...rs, dep, svc };
				d.value = doc;
			});
		}, { immediate: true });
		const label = (code) => (names.value[code] ? names.value[code] + " · " + code : code || "—");
		return {
			d, note, __,
			alloc: computed(() => String((d.value && d.value.allocation_warnings) || "").split("\n").filter(Boolean)),
			rows: computed(() => {
				const x = d.value;
				const all = (rows, field, map) => (rows || []).map((r) => map[r[field]] || r[field]).join(", ") || __("Mọi khoa, dịch vụ đủ điều kiện");
				const link = (dt, name) => (name ? recordOf(dt, name) : "");
				return [
					[__("Năm tài chính"), String(x.fiscal_year || "—")],
					[__("Ngày tính giá"), ngay(x.costing_date)],
					[__("Bộ tham số"), label(x.parameter_set), link("NC Costing Parameter Set", x.parameter_set)],
					[__("Số liệu kế toán"), x.accounting_import || "—", link("NC Accounting Import", x.accounting_import)],
					[__("Loại giá"), label(x.price_category), link("NC Price Category", x.price_category)],
					[__("Kịch bản sản lượng"), x.volume_scenario || "—"],
					[__("Cách phân bổ chi phí tuân thủ"), x.compliance_allocation_mode || "—"],
					...(x.autonomy_group
						? [
								[__("Phụ cấp: nhóm tự chủ, hạng cơ sở"), [x.autonomy_group, x.facility_class].filter(Boolean).join(" · ")],
								[__("Phụ cấp: bộ mức nhà nước"), label(x.state_rate_set), link("NC Allowance Rate Set", x.state_rate_set)],
								[__("Phụ cấp: bộ mức của đơn vị"), x.hospital_rate_set ? label(x.hospital_rate_set) : __("Chưa khai, dùng mức nhà nước"), link("NC Allowance Rate Set", x.hospital_rate_set)],
								[__("Phụ cấp: tỷ lệ do ngân sách nhà nước bảo đảm"), ["Nhóm 1", "Nhóm 2"].includes(x.autonomy_group) ? __("0%, cố định với {0}", [x.autonomy_group]) : __("{0}% (đề xuất {1}%)", [n2(x.surgery_state_pct), n2(x.surgery_state_pct_suggested)]) + (x.surgery_state_pct_reason ? " · " + x.surgery_state_pct_reason : "")],
								[__("Phụ cấp: hệ số quy đổi quỹ trực"), x.oncall_factor ? __("{0} (đề xuất {1})", [n6(x.oncall_factor), n6(x.oncall_factor_suggested)]) + (x.oncall_factor_reason ? " · " + x.oncall_factor_reason : "") : "—"],
								...(x.surgery_split_confirmed ? [[__("Chạy khi số kế toán chưa tách phụ cấp"), x.surgery_split_reason]] : []),
							]
						: []),
					[__("Phạm vi khoa"), all(x.scope_departments, "department", names.value.dep)],
					[__("Phạm vi dịch vụ"), all(x.scope_services, "technical_service", names.value.svc)],
				];
			}),
		};
	},
};
</script>
