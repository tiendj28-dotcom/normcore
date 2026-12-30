<template>
	<section v-if="!readOnly" class="card" style="flex:1 1 480px">
		<h2>{{ __("Phiếu khảo sát giá") }}</h2>
		<p class="mut">{{ __("Tải tệp Excel gửi cơ sở này điền giá, rồi nạp lại ở Nhập từ Excel, bộ Giá tham chiếu.") }}</p>
		<NcPicker v-model="s.category" doctype="NC Price Category" title-field="category_name" :label="__('Loại giá')" required />
		<NcPicker v-model="s.specialty" doctype="NC Specialty" title-field="specialty_name" :label="s.services.length ? __('Chuyên khoa (chỉ ghi vào phiếu)') : __('Chuyên khoa')" />
		<NcPicker :key="s.services.length" doctype="NC Technical Service" title-field="service_name" :filters="{ is_active: 1 }" :label="__('Hoặc chọn từng dịch vụ')" @picked="addService" />
		<p v-if="s.services.length" class="acts"><span v-for="v in s.services" :key="v.name" class="tag">{{ v.title || v.name }} <button type="button" class="nc-x" :aria-label="__('Bỏ {0}', [v.title || v.name])" @click="s.services = s.services.filter((k) => k !== v)">×</button></span></p>
		<p class="mut">{{ s.services.length ? __("Phiếu chỉ gồm {0} dịch vụ đã chọn.", [s.services.length]) : __("Chọn chuyên khoa thì phiếu gồm mọi dịch vụ đang dùng của chuyên khoa đó.") }}</p>
		<p v-if="n1" class="note e pre" role="alert">{{ n1 }}</p>
		<button type="button" class="b" :disabled="b1 || !s.category || !(s.specialty || s.services.length)" @click="survey">{{ __("Tải phiếu khảo sát") }}</button>
	</section>
	<section v-if="!readOnly" class="card" style="flex:1 1 480px">
		<h2>{{ __("Trích bảng giá từ PDF bằng AI") }}</h2>
		<p class="mut">{{ __("Mỗi dòng trích được thành một giá tham chiếu ở trạng thái Đề xuất. Phải đối chiếu từng dòng với tệp gốc rồi mới xác nhận.") }}</p>
		<NcPicker v-model="x.category" doctype="NC Price Category" title-field="category_name" :label="__('Loại giá')" required />
		<label>{{ __("Tệp PDF") }} *<input type="file" accept=".pdf" @change="x.file = $event.target.files[0]" /></label>
		<label>{{ __("Số văn bản nguồn") }}<input v-model="x.no" type="text" /></label>
		<label>{{ __("Ngày hiệu lực khi tệp không ghi") }}<input v-model="x.date" type="date" /></label>
		<div v-if="n2" class="note e" role="alert"><p class="pre">{{ n2 }}</p><p class="acts"><a :href="manual">{{ __("Nhập tay") }}</a><a v-if="canImport" href="#tc.xl">{{ __("Nhập từ Excel") }}</a></p></div>
		<template v-if="st">
			<p class="note" role="status">{{ __("Đã thêm {0} giá đề xuất; {1} dòng trùng, {2} dòng bỏ qua, {3} dòng không có trong tệp.", [st.created, dup.length, skip.length, st.not_in_file || 0]) }} {{ __("Mọi dòng là đề xuất của AI, chưa dùng để so sánh cho tới khi được xác nhận.") }}</p>
			<div v-if="dup.length || skip.length" class="tw"><table class="t"><thead><tr><th>{{ __("Dịch vụ trong tệp") }}</th><th>{{ __("Kết quả") }}</th><th>{{ __("Lý do") }}</th></tr></thead>
				<tbody><tr v-for="(r, i) in dup" :key="'d' + i"><td>{{ r.service_name }}</td><td>{{ __("Trùng") }}</td><td>{{ r.message }}</td></tr><tr v-for="(r, i) in skip" :key="'s' + i"><td>{{ r.service_name || "—" }}</td><td>{{ __("Bỏ qua") }}</td><td>{{ r.reason }}</td></tr></tbody></table></div>
			<details v-if="fresh.length" open><summary>{{ __("Các dòng vừa trích ({0})", [fresh.length]) }}</summary>
				<div class="tw"><table class="t"><thead><tr><th>{{ __("Dịch vụ trong tệp") }}</th><th>{{ __("Dịch vụ của viện") }}</th><th class="num">{{ __("Giá") }}</th><th>{{ __("Hiệu lực") }}</th><th>{{ __("Trạng thái") }}</th><th></th></tr></thead>
					<tbody><tr v-for="r in fresh" :key="r.name"><td>{{ r.service_name_raw }}</td><td>{{ r.technical_service_label || r.technical_service || __("Chưa khớp") }}</td><td class="num">{{ dg(r.price) }}</td><td>{{ ngay(r.effective_date) }}</td><td>{{ r.status }}</td><td><a class="b s" :href="recordOf('NC Benchmark Price', r.name)">{{ __("Đối chiếu") }}</a></td></tr></tbody></table></div></details>
		</template>
		<button type="button" class="b" :disabled="b2 || !x.category || !x.file" @click="extract">{{ b2 ? __("AI đang đọc tệp…") : __("Trích bảng giá") }}</button>
	</section>
</template>

<script>
import { computed, reactive, ref } from "vue";
import NcPicker from "../../components/NcPicker.vue";
import { call, getList } from "../../api.js";
import { useJob, useWork } from "../../load.js";
import { download, uploadPrivate } from "../../upload.js";
import { withNames } from "../../names.js";
import { recordOf } from "../../routes.js";
import { dg, ngay } from "../../format.js";
import { __ } from "../../i18n.js";

// Dưới form cơ sở tham chiếu (FR-BM-008, FR-AI-009; SCR-DSK-025).
export default {
	name: "BenchFacility",
	components: { NcPicker },
	props: { name: { type: String, required: true }, readOnly: Boolean },
	setup(props) {
		const s = reactive({ category: "", specialty: "", services: [] });
		const x = reactive({ category: "", file: null, no: "", date: "" });
		const st = ref(null);
		const fresh = ref([]);
		const a = useWork();
		const b = useWork();
		const wait = useJob();
		return {
			s, x, st, fresh, recordOf, dg, ngay, __,
			dup: computed(() => st.value.duplicates || []),
			skip: computed(() => st.value.skipped || []),
			manual: computed(() => "#" + location.hash.slice(1).split("/")[0] + "/+facility=" + encodeURIComponent(props.name)),
			canImport: ((window.nc_boot.boot || {}).personas || []).some((p) => p.key === "tc"),
			addService: (o) => s.services.some((k) => k.name === o.name) || (s.services = [...s.services, { name: o.name, title: o.title }]), b1: a.busy, n1: a.note, b2: b.busy, n2: b.note,
			survey: () => a.work(() => download("normcore.api.benchmark.download_price_survey", { facility: props.name, price_category: s.category, specialty: s.specialty || null, services: s.services.length ? s.services.map((v) => v.name) : null })),
			extract: () =>
				b.work(async () => {
					st.value = null;
					fresh.value = [];
					const file_url = await uploadPrivate(x.file);
					const { job_id } = await call("normcore.api.benchmark_ai.start_price_list_extraction", { facility: props.name, price_category: x.category, file_url, source_doc_no: x.no || null, default_effective_date: x.date || null });
					const r = await wait(() => call("normcore.api.benchmark_ai.get_price_list_extraction_status", { job_id }));
					if (!r) return;
					if (r.status !== "done") throw new Error(r.message || __("Không đọc được bảng giá. Thử lại sau."));
					st.value = r;
					if (r.log) fresh.value = await withNames(await getList("NC Benchmark Price", { ai_log: r.log }, ["name", "service_name_raw", "technical_service", "price", "effective_date", "status"], { limit_page_length: 0 }), ["technical_service"]);
				}),
		};
	},
};
</script>
