<template>
	<section v-if="!readOnly" class="card" style="flex:1 1 480px">
		<h2>{{ __("Phiếu khảo sát giá") }}</h2>
		<p class="mut">{{ __("Tải tệp Excel gửi cơ sở này điền giá, rồi nạp lại ở Nhập từ Excel, bộ Giá tham chiếu.") }}</p>
		<NcPicker v-model="s.category" doctype="NC Price Category" title-field="category_name" :label="__('Loại giá')" required />
		<NcPicker v-model="s.specialty" doctype="NC Specialty" title-field="specialty_name" :label="__('Chuyên khoa')" required />
		<p v-if="n1" class="note e pre" role="alert">{{ n1 }}</p>
		<button type="button" class="b" :disabled="b1 || !s.category || !s.specialty" @click="survey">{{ __("Tải phiếu khảo sát") }}</button>
	</section>
	<section v-if="!readOnly" class="card" style="flex:1 1 480px">
		<h2>{{ __("Trích bảng giá từ PDF bằng AI") }}</h2>
		<p class="mut">{{ __("Mỗi dòng trích được thành một giá tham chiếu ở trạng thái Đề xuất, người dùng xác nhận sau.") }}</p>
		<NcPicker v-model="x.category" doctype="NC Price Category" title-field="category_name" :label="__('Loại giá')" required />
		<label>{{ __("Tệp PDF") }} *<input type="file" accept=".pdf" @change="x.file = $event.target.files[0]" /></label>
		<label>{{ __("Số văn bản nguồn") }}<input v-model="x.no" type="text" /></label>
		<label>{{ __("Ngày hiệu lực khi tệp không ghi") }}<input v-model="x.date" type="date" /></label>
		<p v-if="n2" class="note e pre" role="alert">{{ n2 }}</p>
		<p v-if="done" class="note" role="status">{{ done }} <a href="#" @click.prevent="toList">{{ __("Xem giá tham chiếu") }}</a></p>
		<button type="button" class="b" :disabled="b2 || !x.category || !x.file" @click="extract">{{ b2 ? __("AI đang đọc tệp…") : __("Trích bảng giá") }}</button>
	</section>
</template>

<script>
import { reactive, ref } from "vue";
import NcPicker from "../../components/NcPicker.vue";
import { call } from "../../api.js";
import { useJob, useWork } from "../../load.js";
import { download, uploadPrivate } from "../../upload.js";
import { __ } from "../../i18n.js";

// Dưới form cơ sở tham chiếu (FR-BM-008, FR-AI-009; SCR-DSK-025).
export default {
	name: "BenchFacility",
	components: { NcPicker },
	props: { name: { type: String, required: true }, readOnly: Boolean },
	setup(props) {
		const s = reactive({ category: "", specialty: "" });
		const x = reactive({ category: "", file: null, no: "", date: "" });
		const done = ref("");
		const a = useWork();
		const b = useWork();
		const wait = useJob();
		return {
			s, x, done, __, b1: a.busy, n1: a.note, b2: b.busy, n2: b.note,
			toList: () => (location.hash = location.hash.split("/")[0]),
			survey: () => a.work(() => download("normcore.api.benchmark.download_price_survey", { facility: props.name, price_category: s.category, specialty: s.specialty })),
			extract: () =>
				b.work(async () => {
					done.value = "";
					const file_url = await uploadPrivate(x.file);
					const { job_id } = await call("normcore.api.benchmark_ai.start_price_list_extraction", { facility: props.name, price_category: x.category, file_url, source_doc_no: x.no || null, default_effective_date: x.date || null });
					const st = await wait(() => call("normcore.api.benchmark_ai.get_price_list_extraction_status", { job_id }));
					if (!st) return;
					if (st.status !== "done") throw new Error(st.message || __("Không đọc được bảng giá. Thử lại sau."));
					done.value = __("Đã thêm {0} giá đề xuất; {1} dòng trùng, {2} dòng bỏ qua, {3} dòng không có trong tệp.", [st.created, (st.duplicates || []).length, (st.skipped || []).length, st.not_in_file || 0]);
				}),
		};
	},
};
</script>
