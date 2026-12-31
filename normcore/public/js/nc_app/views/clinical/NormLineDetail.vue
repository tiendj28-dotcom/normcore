<template>
	<dl class="kv">
		<div v-for="r in rows" :key="r[0]"><dt>{{ r[0] }}</dt><dd>{{ r[1] }}</dd></div>
	</dl>
</template>

<script>
import { computed } from "vue";
import { ROLE, perCase } from "../../allowance.js";
import { COMPONENT_LABEL } from "../../names.js";
import { n2, ngayGio } from "../../format.js";
import { q4 } from "./clinical.js";
import { __ } from "../../i18n.js";

// Mọi thông tin của một dòng định mức, xem được cả khi bộ đã khóa (NORM-115 T62).
export default {
	name: "NormLineDetail",
	props: { line: { type: Object, required: true }, levels: { type: Array, default: () => [] }, paraclinical: Boolean, names: { type: Object, default: () => ({}) } },
	setup(props) {
		return {
			rows: computed(() => {
				const l = props.line;
				const level = props.levels.find((x) => x.value === l.cost_level);
				const attach = l.attach_equipment ? __("Thiết bị {0}", [l.attach_equipment]) : l.attach_to;
				if (perCase(l))
					return [
						[__("Mã dòng"), l.line_id],
						[__("Cách tính"), __("Phụ cấp phẫu thuật, thủ thuật theo ca")],
						[__("Vai trò"), __(ROLE[l.allowance_role])],
						[__("Số người mỗi ca"), q4(l.hospital_qty)],
						[__("Số người tối đa"), l.authority_qty ? q4(l.authority_qty) : ""],
						[__("Văn bản quy định số người"), l.authority_ref],
						[__("Bộ mức đang áp dụng"), l.rate_set],
						[__("Mức của đơn vị"), l.rate_capped ? __("Cao hơn mức nhà nước, đã dùng mức nhà nước") : ""],
						[__("Căn cứ"), l.basis],
						[__("Ghi rõ căn cứ"), l.basis_ref],
						[__("Lý do loại trừ"), l.excluded ? l.exclude_reason : ""],
						[__("Xác nhận"), l.confirmed_by ? (props.names[l.confirmed_by] || l.confirmed_by) + " · " + ngayGio(l.confirmed_on) : __("Chưa xác nhận")],
					].filter((r) => r[1] != null && r[1] !== "");
				return [
					[__("Mã dòng"), l.line_id],
					[__("Dòng nguồn lực của quy trình"), l.procedure_resource_row],
					[__("Thành phần"), COMPONENT_LABEL[l.component] || l.component],
					[__("Số người"), l.component === "LABOR" ? l.headcount : ""],
					[__("Định mức bệnh viện"), q4(l.hospital_qty) + " " + (l.uom || "")],
					[__("Định mức cơ quan ban hành"), l.authority_qty ? q4(l.authority_qty) + " " + (l.uom || "") : ""],
					[__("Văn bản của định mức ban hành"), l.authority_ref],
					[__("Định mức áp dụng"), q4(l.applied_qty) + " " + (l.uom || "")],
					[__("Hao hụt (%)"), l.wastage_rate ? n2(l.wastage_rate) : ""],
					[__("Lý do hao hụt vượt trần"), l.wastage_reason],
					[__("Căn cứ"), l.basis],
					[__("Ghi rõ căn cứ"), l.basis_ref],
					[__("Mức tính chi phí"), props.paraclinical ? (level ? level.label : l.cost_level) : ""],
					[__("Nhân hệ số k"), props.paraclinical ? (+l.apply_k ? __("Có") : __("Không")) : ""],
					[__("Gắn với"), attach],
					[__("Khoản mục của mẫu"), l.template_item],
					[__("Lý do loại trừ"), l.excluded ? l.exclude_reason : ""],
					[__("Trùng nguồn lực với dòng"), (l.duplicate_of || []).join(", ")],
					[__("Xác nhận"), l.confirmed_by ? (props.names[l.confirmed_by] || l.confirmed_by) + " · " + ngayGio(l.confirmed_on) : __("Chưa xác nhận")],
				].filter((r) => r[1] != null && r[1] !== "");
			}),
		};
	},
};
</script>
