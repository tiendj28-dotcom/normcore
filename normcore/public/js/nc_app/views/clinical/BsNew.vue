<template>
	<NcScreen :title="__('Soạn quy trình mới')" :sub="__('Chọn dịch vụ và khoa, rồi tạo bản nháp trống hoặc nhờ AI soạn dự thảo.')" :state="state" :error="error" :read-only="readOnly" @retry="reload">
		<section class="card" style="flex:1 1 420px">
			<h2>{{ __("1. Dịch vụ và nguồn") }}</h2>
			<NcPicker v-model="service" doctype="NC Technical Service" title-field="service_name" :filters="{ is_active: 1 }" :label="__('Dịch vụ')" required />
			<label>{{ __("Khoa") }} *
				<select v-model="department"><option value="">—</option><option v-for="d in departments" :key="d.name" :value="d.name">{{ d.department_name }} · {{ d.name }}</option></select>
			</label>
			<p v-if="existing && !done" class="note w">{{ existingPublished ? __("Khoa đã có quy trình ban hành cho dịch vụ này. Mở quy trình đó rồi tạo phiên bản sửa đổi:") : __("Khoa đã có bản đang soạn hoặc đang duyệt cho dịch vụ này:") }} <a :href="'#bs.soan/' + encodeURIComponent(existing)">{{ existing }}</a></p>
			<template v-if="prep">
				<h3>{{ __("Nguồn gửi cho AI") }}</h3>
				<ul v-if="prep.sources.length" class="ql"><li v-for="s in prep.sources" :key="s.name">{{ s.section_no }} {{ s.heading }} <span class="mut">{{ s.doc_number }}</span> <button type="button" class="b s" @click="look(s)">{{ __("Xem") }}</button></li></ul>
				<div v-else-if="!extra.length" class="note w"><p>{{ __("Dịch vụ này chưa gắn với mục hướng dẫn nào còn hiệu lực. Không chọn thêm nguồn thì hệ thống chỉ dựng khung các mục, không gọi AI; nội dung phải soạn tay.") }}</p>
					<label><input v-model="noSource" type="checkbox" /> {{ __("Tôi đồng ý chỉ tạo khung, không có căn cứ") }}</label></div>
				<p v-if="prep.current_procedure" class="mut">{{ __("Quy trình đang ban hành {0} (v{1}) cũng được gửi kèm để AI tham khảo khi có nguồn.", [prep.current_procedure.name, prep.current_procedure.version_no]) }}</p>
				<template v-if="(prep.moh_volumes || []).length"><h3>{{ __("Tập hướng dẫn của Bộ Y tế cho chuyên khoa này") }}</h3>
					<ul class="ql"><li v-for="v in prep.moh_volumes" :key="v.so_qd">{{ v.so_qd }} · {{ v.ten_tai_lieu }}<template v-if="v.hieu_luc_tu"> · {{ __("hiệu lực từ {0}", [ngay(v.hieu_luc_tu)]) }}</template> <span class="tag" :class="v.loaded ? 'p' : 'w'">{{ v.loaded ? __("Đã có trong thư viện") : __("Chưa có trong thư viện") }}</span></li></ul>
					<p class="mut">{{ __("Tập chưa có thì nhờ người quản lý văn bản nạp vào thư viện và lập chỉ mục.") }}</p></template>
				<template v-if="extra.length"><h3>{{ __("Mục chọn thêm ({0}/{1})", [extra.length, MAX_EXTRA]) }}</h3>
					<ul class="ql"><li v-for="m in extra" :key="m.name">{{ m.section_no }} {{ m.heading }} <span class="mut">{{ m.doc_number }}</span> <button type="button" class="b s" @click="look(m)">{{ __("Xem") }}</button> <button type="button" class="b s" @click="toggle(m)">{{ __("Bỏ") }}</button></li></ul></template>
				<template v-if="matches.length"><h3>{{ __("Mục của Bộ Y tế có thể liên quan") }}</h3>
					<ul class="ql"><li v-for="m in matches" :key="m.name"><label><input type="checkbox" :checked="picked(m)" :disabled="!picked(m) && extra.length >= MAX_EXTRA" @change="toggle(m)" /> {{ m.section_no }} {{ m.heading }} <span class="mut">{{ m.doc_number }}</span></label> <button type="button" class="b s" @click="look(m)">{{ __("Xem") }}</button></li></ul></template>
				<form class="tbar" @submit.prevent="find"><label>{{ __("Tìm thêm mục hướng dẫn") }}<input v-model="q" type="search" /></label><button type="submit" class="b s" :disabled="q.trim().length < 2 || busy">{{ __("Tìm") }}</button></form>
				<p v-if="contentOnly" class="note w" role="status">{{ __("Không mục nào có tên chứa “{0}”. Các mục dưới đây chỉ nhắc tới trong nội dung, mục nhắc nhiều đứng trước.", [asked]) }}</p>
				<ul v-if="found" class="ql"><li v-for="m in found" :key="m.name"><label><input type="checkbox" :checked="picked(m)" :disabled="!picked(m) && extra.length >= MAX_EXTRA" @change="toggle(m)" /> {{ m.section_no }} {{ m.heading }} <span class="mut">{{ m.doc_number }}</span></label> <button type="button" class="b s" @click="look(m)">{{ __("Xem") }}</button><small v-if="+m.content_only && m.snippet" class="mut" style="display:block">{{ m.snippet }}</small></li><li v-if="!found.length" class="mut">{{ __("Không thấy mục nào phù hợp.") }}</li></ul>
				<p v-if="extra.length >= MAX_EXTRA" class="mut">{{ __("Đã chọn đủ {0} mục. Bỏ bớt để chọn mục khác.", [MAX_EXTRA]) }}</p>
				<p v-if="src" class="note i" role="status">{{ src.doc_number }} · {{ src.section_no }}: <a v-if="src.file_url" :href="src.file_url + (src.file_kind === 'pdf' && src.page_from ? '#page=' + src.page_from : '')" target="_blank" rel="noopener">{{ src.page_from ? __("Mở tệp ở trang {0}", [src.page_from]) : __("Mở tệp gốc") }}</a><span v-else>{{ __("Văn bản chưa có tệp gốc.") }}</span></p>
			</template>
		</section>
		<section class="card" style="flex:1 1 420px">
			<h2>{{ __("2. Yêu cầu") }}</h2>
			<label>{{ __("Yêu cầu của bác sĩ") }}<textarea v-model="request" rows="6" :maxlength="MAX_CHARS"></textarea></label>
			<p class="mut">{{ __("{0}/{1} ký tự", [n0(request.length), n0(MAX_CHARS)]) }}</p>
			<p class="mut">{{ __("Bắt buộc khi nhờ AI soạn. Không ghi tên hay thông tin nhận dạng của người bệnh.") }}</p>
			<h2 v-if="job || err || done || (prep && !prep.ai_enabled)">{{ __("3. Soạn") }}</h2>
			<p v-if="prep && !prep.ai_enabled" class="note w">{{ __("Chức năng AI đang tắt. Tạo bản nháp trống rồi tự soạn, hoặc nhờ quản trị bật AI.") }}</p>
			<p v-if="job" class="note" role="status">{{ job.status === "queued" ? __("Đang chờ tới lượt soạn…") : __("AI đang soạn dự thảo…") }} {{ __("Có thể rời màn hình này; bản nháp sẽ nằm trong danh sách quy trình.") }}</p>
			<p v-if="err" class="note e pre" role="alert">{{ err }} <a v-if="clash" :href="'#bs.soan/' + encodeURIComponent(clash)">{{ __("Mở quy trình đã có {0}", [clash]) }}</a></p>
			<div v-if="done" class="note" :class="done.skeleton ? 'w' : 'i'" role="status">
				<strong>{{ done.skeleton ? __("Đã tạo bản nháp chỉ có khung các mục") : __("AI đã soạn xong dự thảo") }}</strong>
				<p v-if="+done.rejected">{{ __("Đã bỏ {0} trích dẫn AI đưa ra không khớp nguyên văn nguồn.", [done.rejected]) }}</p>
				<p v-if="deviations">{{ __("{0} chỗ khác với hướng dẫn, cần ghi lý do.", [deviations]) }}</p>
				<ul v-if="warningsOf.length"><li v-for="(w, i) in warningsOf" :key="i">{{ w }}</li></ul>
				<template v-if="aiNotes.length"><p>{{ __("Ghi chú của AI:") }}</p><ul><li v-for="(w, i) in aiNotes" :key="i">{{ w }}</li></ul></template>
				<p><a class="b s p" :href="'#bs.soan/' + encodeURIComponent(done.procedure)">{{ __("Mở bản nháp {0}", [done.procedure]) }}</a></p>
			</div>
			<p v-if="err && failed" class="mut">{{ __("Yêu cầu vẫn được giữ. Bấm Nhờ AI soạn để thử lại, hoặc tạo bản nháp trống.") }}</p>
		</section>
		<template #act>
			<p>{{ done ? __("Bản nháp đã tạo xong. Mở bản nháp để soạn tiếp.") : existing ? __("Mở quy trình đã có để soạn tiếp.") : missing ? __("Còn thiếu: {0}.", [missing]) : aiMissing || __("Dự thảo của AI luôn là bản nháp, phải chấp nhận từng đề xuất trước khi gửi duyệt.") }}</p>
			<div class="bs">
				<button type="button" class="b" :disabled="!!missing || busy || !!job || !!existing" @click="create">{{ __("Tạo bản nháp trống") }}</button>
				<button type="button" class="b p" :disabled="!!missing || !!aiMissing || busy || !!job || !!existing" @click="draft">{{ prep && prep.no_sources && !extra.length ? __("Tạo khung quy trình") : __("Nhờ AI soạn") }}</button>
			</div>
		</template>
	</NcScreen>
</template>

<script>
import { computed, onBeforeUnmount, ref, watch } from "vue";
import NcScreen from "../../components/NcScreen.vue";
import NcPicker from "../../components/NcPicker.vue";
import { call } from "../../api.js";
import { useLoad, toastNext } from "../../load.js";
import { n0, ngay } from "../../format.js";
import { __ } from "../../i18n.js";

const MAX_EXTRA = 20; // bằng MAX_EXTRA_SECTIONS, MAX_REQUEST_CHARS của api/procedure.py; máy chủ kiểm lại
const MAX_CHARS = 5000;
// bs.moi (SCR-DSK-008; NORM-115 T1): procedure.find_existing, create_procedure, prepare_ai_draft, search_extra_sources,
// start_ai_draft, get_ai_draft_status. Soạn chạy nền; màn hình hỏi tiến độ mỗi 2 giây.
export default {
	name: "BsNew",
	components: { NcScreen, NcPicker },
	props: { arg: { type: String, default: "" }, readOnly: Boolean },
	setup(props) {
		const { state, data, error, reload } = useLoad(async () => ({
			departments: await call("normcore.api.procedure.get_departments"), // chỉ khoa được gán (NORM-116 YC-05)
		}));
		const service = ref(props.arg || ""); // dịch vụ điền sẵn từ hash được tính là đã chọn (NORM-115 L7)
		const department = ref("");
		// Chỉ một khoa thì điền sẵn (G8).
		watch(data, (v) => v && v.departments.length === 1 && !department.value && (department.value = v.departments[0].name));
		const missing = computed(() => [!service.value && __("dịch vụ"), !department.value && __("khoa")].filter(Boolean).join(", "));
		const request = ref("");
		const existing = ref("");
		const existingPublished = ref(false);
		const clash = ref("");
		const done = ref(null);
		const src = ref(null);
		const prep = ref(null);
		const noSource = ref(false);
		const extra = ref([]);
		const q = ref("");
		const found = ref(null);
		const asked = ref(""); // từ khóa của kết quả đang hiện
		const err = ref("");
		const failed = ref(false);
		const busy = ref(false);
		const job = ref(null);
		let token = 0;
		let timer = 0;
		let gone = false;
		watch([service, department], async () => {
			const my = ++token;
			existing.value = err.value = clash.value = "";
			prep.value = found.value = done.value = src.value = null;
			extra.value = [];
			noSource.value = failed.value = false;
			if (!service.value || !department.value) return;
			const args = { technical_service: service.value, department: department.value };
			try {
				const r = await call("normcore.api.procedure.find_existing", args);
				if (my !== token) return;
				existing.value = r.draft || r.published || "";
				existingPublished.value = !r.draft && !!r.published;
				if (existing.value) return;
				const p = await call("normcore.api.procedure.prepare_ai_draft", args);
				if (my !== token) return;
				prep.value = p;
				extra.value = (p.moh_matches || []).filter((m) => m.exact).slice(0, MAX_EXTRA); // trùng hẳn tên thì chọn sẵn
			} catch (e) {
				if (my === token) err.value = e.message;
			}
		}, { immediate: true });
		onBeforeUnmount(() => ((gone = true), clearTimeout(timer)));
		const open = (name) => (location.hash = "#bs.soan/" + encodeURIComponent(name));
		async function work(fn) {
			busy.value = true;
			err.value = clash.value = "";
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
				// Có điều phải nói (chỉ dựng khung, trích dẫn bị bỏ, cảnh báo) thì ở lại cho người dùng đọc trước.
				if (s.skeleton || +s.rejected || (s.warnings || []).length) {
					existing.value = s.procedure;
					done.value = s;
					return;
				}
				toastNext(__("AI đã soạn xong dự thảo {0}", [s.procedure]));
				return void open(s.procedure);
			}
			if (s.status === "failed" || s.status === "unknown") {
				job.value = null;
				failed.value = true;
				clash.value = s.existing_procedure || "";
				err.value = s.error || __("Không theo dõi được lượt soạn này. Kiểm tra danh sách quy trình trước khi thử lại.");
				return;
			}
			job.value = s;
			timer = setTimeout(() => poll(id), 2000);
		}
		const lines = computed(() => (done.value && done.value.warnings) || []);
		const NOTE = "AI ghi chú: ";
		return {
			existingPublished, clash, done, src, MAX_EXTRA, MAX_CHARS, n0, ngay,
			picked: (m) => extra.value.some((x) => x.name === m.name),
			toggle: (m) => (extra.value = extra.value.some((x) => x.name === m.name) ? extra.value.filter((x) => x.name !== m.name) : [...extra.value, m]),
			look: (m) => work(async () => (src.value = await call("normcore.api.library.get_source_view", { section: m.name }))),
			deviations: computed(() => lines.value.filter((w) => w.includes("Khác biệt")).length),
			warningsOf: computed(() => lines.value.filter((w) => !w.startsWith(NOTE))),
			aiNotes: computed(() => lines.value.filter((w) => w.startsWith(NOTE)).map((w) => w.slice(NOTE.length))),
			missing, state, error, reload, service, department, request, existing, prep, noSource, extra, q, found, err, failed, busy, job, __,
			departments: computed(() => (data.value ? data.value.departments : [])),
			matches: computed(() => (prep.value ? prep.value.moh_matches || [] : [])),
			aiMissing: computed(() => {
				if (!prep.value) return err.value ? __("Chưa lấy được nguồn hướng dẫn nên chưa nhờ AI soạn được.") : __("Đang lấy nguồn hướng dẫn…");
				if (!prep.value.ai_enabled) return __("AI đang tắt, chỉ tạo được bản nháp trống.");
				if (!request.value.trim()) return __("Nhập yêu cầu để nhờ AI soạn, hoặc tạo bản nháp trống.");
				return prep.value.no_sources && !extra.value.length && !noSource.value ? __("Chọn thêm nguồn hoặc đồng ý chỉ tạo khung.") : "";
			}),
			asked,
			contentOnly: computed(() => !!(found.value && found.value.length) && found.value.every((m) => +m.content_only)),
			find: () => work(async () => {
				const query = q.value.trim();
				found.value = await call("normcore.api.procedure.search_extra_sources", { query, technical_service: service.value });
				asked.value = query;
			}),
			create: () => work(async () => {
				const r = await call("normcore.api.procedure.create_procedure", { technical_service: service.value, department: department.value, doctor_request: request.value.trim() || null });
				open(typeof r === "string" ? r : r.name);
			}),
			draft: () => work(async () => {
				const r = await call("normcore.api.procedure.start_ai_draft", { technical_service: service.value, department: department.value, doctor_request: request.value.trim(), extra_sections: extra.value.map((m) => m.name), confirm_no_source: noSource.value ? 1 : 0 });
				job.value = { status: "queued" };
				poll(r.job_id);
			}),
		};
	},
};
</script>
