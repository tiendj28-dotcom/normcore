<template>
	<NcScreen :title="__('Soạn quy trình mới')" :sub="__('Chọn dịch vụ và khoa, rồi tạo bản nháp trống hoặc nhờ AI soạn dự thảo.')" :state="state" :error="error" :read-only="readOnly" @retry="reload">
		<section class="card" style="flex:1 1 420px">
			<h2>{{ __("1. Dịch vụ và nguồn") }}</h2>
			<NcPicker v-model="service" doctype="NC Technical Service" title-field="service_name" :filters="{ is_active: 1 }" :label="__('Dịch vụ')" required />
			<label>{{ __("Khoa") }} *
				<select v-model="department"><option value="">—</option><option v-for="d in departments" :key="d.name" :value="d.name">{{ d.department_name }} · {{ d.name }}</option></select>
			</label>
			<p v-if="existing" class="note">{{ __("Đã có quy trình cho cặp này") }}: <a :href="'#bs.soan/' + encodeURIComponent(existing)">{{ existing }}</a></p>
			<template v-if="prep">
				<h3>{{ __("Nguồn gửi cho AI") }}</h3>
				<ul v-if="prep.sources.length" class="ql"><li v-for="s in prep.sources" :key="s.name">{{ s.section_no }} {{ s.heading }} <span class="mut">{{ s.doc_number }}</span></li></ul>
				<div v-else class="note w"><p>{{ __("Dịch vụ này chưa gắn với mục hướng dẫn nào còn hiệu lực. AI vẫn soạn được nhưng không có trích dẫn.") }}</p>
					<label><input v-model="noSource" type="checkbox" /> {{ __("Tôi đồng ý soạn khi không có căn cứ") }}</label></div>
				<template v-if="matches.length"><h3>{{ __("Mục của Bộ Y tế có thể liên quan") }}</h3>
					<ul class="ql"><li v-for="m in matches" :key="m.name"><label><input v-model="extra" type="checkbox" :value="m.name" /> {{ m.section_no }} {{ m.heading }} <span class="mut">{{ m.doc_number }}</span></label></li></ul></template>
				<form class="tbar" @submit.prevent="find"><label>{{ __("Tìm thêm mục hướng dẫn") }}<input v-model="q" type="search" /></label><button type="submit" class="b s" :disabled="!q.trim() || busy">{{ __("Tìm") }}</button></form>
				<ul v-if="found" class="ql"><li v-for="m in found" :key="m.name"><label><input v-model="extra" type="checkbox" :value="m.name" /> {{ m.section_no }} {{ m.heading }} <span class="mut">{{ m.doc_number }}</span></label></li><li v-if="!found.length" class="mut">{{ __("Không thấy mục nào phù hợp.") }}</li></ul>
			</template>
		</section>
		<section class="card" style="flex:1 1 420px">
			<h2>{{ __("2. Yêu cầu") }}</h2>
			<label>{{ __("Yêu cầu của bác sĩ") }}<textarea v-model="request" rows="6"></textarea></label>
			<p class="mut">{{ __("Bắt buộc khi nhờ AI soạn. Không ghi tên hay thông tin nhận dạng của người bệnh.") }}</p>
			<h2 v-if="job || err || (prep && !prep.ai_enabled)">{{ __("3. Soạn") }}</h2>
			<p v-if="prep && !prep.ai_enabled" class="note w">{{ __("Chức năng AI đang tắt. Tạo bản nháp trống rồi tự soạn, hoặc nhờ quản trị bật AI.") }}</p>
			<p v-if="job" class="note" role="status">{{ job.status === "queued" ? __("Đang chờ tới lượt soạn…") : __("AI đang soạn dự thảo…") }} {{ __("Có thể rời màn hình này; bản nháp sẽ nằm trong danh sách quy trình.") }}</p>
			<p v-if="err" class="note e pre" role="alert">{{ err }}</p>
			<p v-if="err && failed" class="mut">{{ __("Yêu cầu vẫn được giữ. Bấm Nhờ AI soạn để thử lại, hoặc tạo bản nháp trống.") }}</p>
		</section>
		<template #act>
			<p>{{ existing ? __("Mở quy trình đã có để soạn tiếp.") : missing ? __("Còn thiếu: {0}.", [missing]) : aiMissing || __("Dự thảo của AI luôn là bản nháp, phải chấp nhận từng đề xuất trước khi gửi duyệt.") }}</p>
			<div class="bs">
				<button type="button" class="b" :disabled="!!missing || busy || !!job || !!existing" @click="create">{{ __("Tạo bản nháp trống") }}</button>
				<button type="button" class="b p" :disabled="!!missing || !!aiMissing || busy || !!job || !!existing" @click="draft">{{ __("Nhờ AI soạn") }}</button>
			</div>
		</template>
	</NcScreen>
</template>

<script>
import { computed, onBeforeUnmount, ref, watch } from "vue";
import NcScreen from "../../components/NcScreen.vue";
import NcPicker from "../../components/NcPicker.vue";
import { call, getList } from "../../api.js";
import { useLoad, toastNext } from "../../load.js";
import { __ } from "../../i18n.js";

// bs.moi (SCR-DSK-008; NORM-115 T1): procedure.find_existing, create_procedure, prepare_ai_draft, search_extra_sources,
// start_ai_draft, get_ai_draft_status. Soạn chạy nền; màn hình hỏi tiến độ mỗi 2 giây.
export default {
	name: "BsNew",
	components: { NcScreen, NcPicker },
	props: { arg: { type: String, default: "" }, readOnly: Boolean },
	setup(props) {
		const { state, data, error, reload } = useLoad(async () => ({
			departments: await getList("NC Department", null, ["name", "department_name"], { order_by: "department_name asc", limit_page_length: 0 }),
		}));
		const service = ref(props.arg || ""); // dịch vụ điền sẵn từ hash được tính là đã chọn (NORM-115 L7)
		const department = ref("");
		// Chỉ một khoa thì điền sẵn (G8).
		watch(data, (v) => v && v.departments.length === 1 && !department.value && (department.value = v.departments[0].name));
		const missing = computed(() => [!service.value && __("dịch vụ"), !department.value && __("khoa")].filter(Boolean).join(", "));
		const request = ref("");
		const existing = ref("");
		const prep = ref(null);
		const noSource = ref(false);
		const extra = ref([]);
		const q = ref("");
		const found = ref(null);
		const err = ref("");
		const failed = ref(false);
		const busy = ref(false);
		const job = ref(null);
		let token = 0;
		let timer = 0;
		let gone = false;
		watch([service, department], async () => {
			const my = ++token;
			existing.value = err.value = "";
			prep.value = found.value = null;
			extra.value = [];
			noSource.value = failed.value = false;
			if (!service.value || !department.value) return;
			const args = { technical_service: service.value, department: department.value };
			try {
				const r = await call("normcore.api.procedure.find_existing", args);
				if (my !== token) return;
				existing.value = r.draft || r.published || "";
				if (existing.value) return;
				const p = await call("normcore.api.procedure.prepare_ai_draft", args);
				if (my !== token) return;
				prep.value = p;
				extra.value = (p.moh_matches || []).filter((m) => m.exact).map((m) => m.name); // trùng hẳn tên thì chọn sẵn, như trang quản trị
			} catch (e) {
				if (my === token) err.value = e.message;
			}
		}, { immediate: true });
		onBeforeUnmount(() => ((gone = true), clearTimeout(timer)));
		const open = (name) => (location.hash = "#bs.soan/" + encodeURIComponent(name));
		async function work(fn) {
			busy.value = true;
			err.value = "";
			failed.value = false;
			try {
				await fn();
			} catch (e) {
				err.value = e.message;
			} finally {
				busy.value = false;
			}
		}
		async function poll(id) {
			let s;
			try {
				s = await call("normcore.api.procedure.get_ai_draft_status", { job_id: id });
			} catch (e) {
				s = { status: "failed", error: e.message };
			}
			if (gone) return;
			if (s.status === "done") {
				job.value = null;
				toastNext(__("AI đã soạn xong dự thảo {0}", [s.procedure]));
				return void open(s.procedure);
			}
			if (s.status === "failed" || s.status === "unknown") {
				job.value = null;
				failed.value = true;
				err.value = s.error || __("Không theo dõi được lượt soạn này. Kiểm tra danh sách quy trình trước khi thử lại.");
				return;
			}
			job.value = s;
			timer = setTimeout(() => poll(id), 2000);
		}
		return {
			missing, state, error, reload, service, department, request, existing, prep, noSource, extra, q, found, err, failed, busy, job, __,
			departments: computed(() => (data.value ? data.value.departments : [])),
			matches: computed(() => (prep.value ? prep.value.moh_matches || [] : [])),
			aiMissing: computed(() => {
				if (!prep.value) return __("Đang lấy nguồn hướng dẫn…");
				if (!prep.value.ai_enabled) return __("AI đang tắt, chỉ tạo được bản nháp trống.");
				if (!request.value.trim()) return __("Nhập yêu cầu để nhờ AI soạn, hoặc tạo bản nháp trống.");
				return prep.value.no_sources && !extra.value.length && !noSource.value ? __("Chọn thêm nguồn hoặc đồng ý soạn không có căn cứ.") : "";
			}),
			find: () => work(async () => (found.value = await call("normcore.api.procedure.search_extra_sources", { query: q.value.trim(), technical_service: service.value }))),
			create: () => work(async () => {
				const r = await call("normcore.api.procedure.create_procedure", { technical_service: service.value, department: department.value, doctor_request: request.value.trim() || null });
				open(typeof r === "string" ? r : r.name);
			}),
			draft: () => work(async () => {
				const r = await call("normcore.api.procedure.start_ai_draft", { technical_service: service.value, department: department.value, doctor_request: request.value.trim(), extra_sections: extra.value, confirm_no_source: noSource.value ? 1 : 0 });
				job.value = { status: "queued" };
				poll(r.job_id);
			}),
		};
	},
};
</script>
