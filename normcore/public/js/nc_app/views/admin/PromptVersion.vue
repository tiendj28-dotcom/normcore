<template>
	<NcScreen :title="d ? __('Mẫu lệnh {0}', [d.template_code]) : __('Thêm mẫu lệnh')" :sub="d ? __('Phiên bản {0}', [d.version]) + (+d.is_active ? ' · ' + __('Đang dùng') : ' · ' + __('Không dùng')) : __('Chọn loại việc của AI rồi nhập nội dung mẫu.')" :state="state" :error="error" :read-only="readOnly" @retry="reload">
		<section class="card" style="flex:2 1 640px">
			<p v-if="!readOnly" class="note i">{{ __("Lưu sẽ tạo phiên bản mới và dùng ngay phiên bản đó. Các phiên bản cũ được giữ nguyên.") }}</p>
			<label v-if="!arg">{{ __("Loại việc") }} *<select v-model="code"><option value="">—</option><option v-for="c in CODES" :key="c[0]" :value="c[0]">{{ __(c[1]) }} · {{ c[0] }}</option></select></label>
			<label v-for="[k, l, n] in PARTS" :key="k">{{ __(l) }} *<textarea v-model="text[k]" :rows="n" :readonly="readOnly" style="width:100%"></textarea></label>
			<p v-if="note && !activating" class="note e pre" role="alert">{{ note }}</p>
			<p v-if="readOnly"><a class="b" :href="back">{{ __("Về danh sách") }}</a></p>
		</section>
		<section v-if="d" class="card" style="flex:1 1 300px">
			<h2>{{ __("Các phiên bản") }}</h2>
			<div class="tw"><table class="t"><tbody><tr v-for="v in versions" :key="v.name">
				<td>{{ v.name === d.name ? __("Phiên bản {0} (đang xem)", [v.version]) : __("Phiên bản {0}", [v.version]) }} <span v-if="+v.is_active" class="tag p">{{ __("Đang dùng") }}</span><br /><small class="mut">{{ ngayGio(v.creation) }}</small></td>
				<td><div class="acts"><a v-if="v.name !== d.name" class="b s" :href="'#qt.ai/' + encodeURIComponent(v.name)">{{ __("Xem") }}</a><button v-if="!readOnly && !+v.is_active" type="button" class="b s" :disabled="busy" @click="((activating = v), (note = ''))">{{ __("Dùng lại") }}</button></div></td></tr></tbody></table></div>
			<h2>{{ __("Các lần gọi gần đây") }}</h2>
			<ul v-if="logs.length"><li v-for="l in logs" :key="l.name"><a :href="'#qt.ai/nk:' + encodeURIComponent(l.name)">{{ ngayGio(l.creation) }}</a> · {{ l.status }}</li></ul>
			<p v-else class="mut">{{ __("Phiên bản này chưa được gọi lần nào.") }}</p>
			<p><a class="b s" href="#qt.ai/nk:">{{ __("Mở nhật ký AI") }}</a></p>
		</section>
		<NcConfirm v-if="activating" :title="__('Dùng lại phiên bản {0}', [activating.version])" :ok-label="__('Dùng phiên bản này')" :identity="{ name: d.template_code, code: activating.name }" :consequence="__('AI dùng phiên bản này từ lần gọi sau; phiên bản đang dùng ngừng lại nhưng vẫn được giữ.')" :busy="busy" :error="note" @close="activating = null" @ok="activate" />
		<template #act>
			<p>{{ __("Mẫu lệnh quyết định AI soạn gì. Đổi xong nên soạn thử một dịch vụ.") }}</p>
			<div class="bs"><a class="b" :href="back">{{ __("Về danh sách") }}</a><button type="button" class="b p" :disabled="busy || !changed || !filled" @click="save">{{ arg ? __("Lưu thành phiên bản mới") : __("Tạo mẫu lệnh") }}</button></div>
		</template>
	</NcScreen>
</template>

<script>
import { computed, reactive, ref } from "vue";
import NcScreen from "../../components/NcScreen.vue";
import NcConfirm from "../../components/NcConfirm.vue";
import { call, getDoc, getList, setValue } from "../../api.js";
import { useLoad, useWork, toastNext } from "../../load.js";
import { ngayGio } from "../../format.js";
import { __ } from "../../i18n.js";

const PARTS = [["system_prompt", "Lệnh hệ thống", 8], ["user_prompt", "Lệnh người dùng", 12], ["output_schema", "Cấu trúc kết quả (JSON)", 10]];
const CODES = [["DRAFT_PROCEDURE", "Soạn dự thảo quy trình"], ["CONSISTENCY_CHECK", "Kiểm tra nhất quán"], ["SUGGEST_NORM_LINK", "Gợi ý liên kết định mức"], ["MAP_SECTION_SERVICE", "Ánh xạ mục với dịch vụ"], ["EXTRACT_PRICE_LIST", "Đọc bảng giá"], ["MATCH_SERVICE_NAME", "Khớp tên dịch vụ"], ["SUGGEST_CLS_NORM", "Gợi ý định mức cận lâm sàng"]];
// qt.ai/<mẫu lệnh> (SCR-DSK-029; FR-AI-014, NORM-115 T14): sửa mẫu lệnh = phiên bản mới, giữ bản cũ; dùng lại bản cũ.
// `arg` trống: thêm mẫu cho một loại việc chưa có mẫu.
export default {
	name: "PromptVersion",
	components: { NcScreen, NcConfirm },
	props: { arg: { type: String, default: "" }, back: { type: String, default: "#qt.ai" }, readOnly: Boolean },
	setup(props) {
		const text = reactive(Object.fromEntries(PARTS.map(([k]) => [k, ""])));
		const code = ref("");
		const versions = ref([]);
		const logs = ref([]);
		const activating = ref(null);
		const { busy, note, work } = useWork();
		const { state, data: d, error, reload } = useLoad(async () => {
			if (!props.arg) return null;
			const doc = await getDoc("NC Prompt Template", props.arg);
			PARTS.forEach(([k]) => (text[k] = doc[k] || ""));
			[versions.value, logs.value] = await Promise.all([
				getList("NC Prompt Template", { template_code: doc.template_code }, ["name", "version", "is_active", "creation"], { order_by: "version desc" }),
				getList("NC AI Log", { prompt_template: doc.name }, ["name", "creation", "status"], { order_by: "creation desc", limit_page_length: 10 }).catch(() => []),
			]);
			return doc;
		});
		return {
			state, d, error, reload, text, code, versions, logs, activating, busy, note, PARTS, CODES, ngayGio, __,
			changed: computed(() => (props.arg ? !!d.value && PARTS.some(([k]) => text[k] !== (d.value[k] || "")) : !!code.value)),
			filled: computed(() => PARTS.every(([k]) => text[k].trim())),
			save: () =>
				work(async () => {
					const r = await call("normcore.api.ai.new_prompt_version", { template_code: props.arg ? d.value.template_code : code.value, ...text });
					toastNext(__("Đã tạo và dùng phiên bản {0}", [r.version]));
					location.hash = "#qt.ai/" + encodeURIComponent(r.name);
				}),
			activate: async () => {
				if (!(await work(() => setValue("NC Prompt Template", activating.value.name, "is_active", 1), __("Đang dùng phiên bản {0}", [activating.value.version])))) return;
				activating.value = null;
				reload();
			},
		};
	},
};
</script>
