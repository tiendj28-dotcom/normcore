<template>
	<NcForm v-if="arg === 'sua'" doctype="NC Settings" :label="__('Tham số vận hành')" back="#qt.ts" :notes="NOTES" :after="LoweredRates" :read-only="readOnly" />
	<NcScreen v-else :title="__('Tham số vận hành')" :sub="__('Cài đặt chung của Normcore.')" :state="state" :error="error" :read-only="readOnly" @retry="reload">
		<section class="card" style="flex:1 1 560px">
			<div class="tw"><table class="t">
				<thead><tr><th>{{ __("Tham số") }}</th><th>{{ __("Ý nghĩa") }}</th><th class="num">{{ __("Giá trị") }}</th></tr></thead>
				<tbody><tr v-for="f in rows" :key="f.key"><td><b>{{ f.label }}</b></td><td class="mut">{{ f.desc }}</td><td class="num">{{ f.value }}</td></tr></tbody>
			</table></div>
			<p v-if="groupNote(data && data.autonomy_group)" class="note i">{{ groupNote(data.autonomy_group) }}</p>
			<p v-if="data && data.facility_logo"><img :src="data.facility_logo" :alt="__('Logo đơn vị')" style="max-height:64px" /></p>
			<p><a v-if="!readOnly" class="b p" href="#qt.ts/sua">{{ __("Sửa tham số, đổi logo") }}</a></p>
		</section>
	</NcScreen>
</template>

<script>
import { computed } from "vue";
import NcScreen from "../../components/NcScreen.vue";
import NcForm from "../../components/NcForm.vue";
import { getDoc } from "../../api.js";
import { useLoad } from "../../load.js";
import { nameMap } from "../../names.js";
import { groupNote } from "../../allowance.js";
import LoweredRates from "./LoweredRates.vue";
import { n0, ngay } from "../../format.js";
import { __ } from "../../i18n.js";

const FIELDS = [
	["facility_name", "Tên đơn vị", "In ở đầu trang quy trình kỹ thuật."],
	["autonomy_group", "Nhóm tự chủ tài chính", "Quyết định cách áp mức phụ cấp phẫu thuật, thủ thuật."],
	["autonomy_doc_no", "Số văn bản phân loại", "Văn bản phân loại đơn vị sự nghiệp công lập."],
	["autonomy_doc_date", "Ngày văn bản phân loại", "Ngày của văn bản trên."],
	["facility_class", "Hạng cơ sở y tế", "Dùng cho mức phụ cấp trực."],
	["min_time_study_cases", "Số ca bấm giờ tối thiểu", "Đủ số ca này mới dùng trung vị bấm giờ làm định mức.", "ca"],
	["price_valid_months", "Hạn tham chiếu đơn giá", "Quá hạn này đơn giá bị coi là cũ.", "tháng"],
	["benchmark_window_months", "Cửa sổ giá tham chiếu", "Chỉ lấy giá tham chiếu trong khoảng gần nhất này.", "tháng"],
	["min_benchmark_facilities", "Số cơ sở tham chiếu tối thiểu", "Đủ số cơ sở này mới so sánh giá.", "cơ sở"],
	["accounting_regime", "Chế độ kế toán", "Dùng cho số liệu kế toán nạp vào."],
	["approval_reminder_days", "Số ngày nhắc duyệt", "Chờ duyệt quá số ngày này thì nhắc người duyệt.", "ngày"],
	["council_secretary", "Thư ký hội đồng", "Người kết luận Thông qua, Từ chối ở cấp hội đồng."],
	["compliance_reminder_days", "Số ngày nhắc hạn hồ sơ", "Bắt đầu nhắc trước ngày hết hạn hồ sơ tuân thủ.", "ngày"],
];
// qt.ts (SCR-DSK-031, NORM-115 L10): đọc NC Settings; #qt.ts/sua mở form sửa (T14).
export default {
	name: "NcSettings",
	components: { NcScreen, NcForm },
	props: { arg: { type: String, default: "" }, readOnly: Boolean },
	setup() {
		const { state, data, error, reload } = useLoad(async () => {
			const doc = await getDoc("NC Settings", "NC Settings");
			return { ...doc, secretary_name: (await nameMap("User", "full_name", [doc.council_secretary]))[doc.council_secretary] };
		});
		const rows = computed(() =>
			data.value
				? FIELDS.map(([key, label, desc, unit]) => {
						const v = key === "council_secretary" ? data.value.secretary_name || data.value[key] : key === "autonomy_doc_date" && data.value[key] ? ngay(data.value[key]) : data.value[key];
						return { key, label: __(label), desc: __(desc), value: v == null || v === "" ? "—" : unit ? n0(v) + " " + __(unit) : v };
					})
				: []
		);
		return { state, data, error, reload, rows, groupNote, LoweredRates, NOTES: { autonomy_group: (doc) => groupNote(doc.autonomy_group) }, __ };
	},
};
</script>
