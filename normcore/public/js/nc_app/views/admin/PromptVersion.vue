<template>
	<NcScreen :title="d ? __('Mẫu lệnh {0}', [d.template_code]) : __('Mẫu lệnh')" :sub="d ? __('Phiên bản {0}', [d.version]) + (+d.is_active ? ' · ' + __('Đang dùng') : '') : ''" :state="state" :error="error" :read-only="readOnly" @retry="reload">
		<section v-if="d" class="card" style="flex:1 1 640px">
			<p v-if="!readOnly" class="note i">{{ __("Lưu sẽ tạo phiên bản mới và dùng ngay phiên bản đó. Các phiên bản cũ được giữ nguyên.") }}</p>
			<label v-for="[k, l, n] in PARTS" :key="k">{{ __(l) }} *<textarea v-model="text[k]" :rows="n" :readonly="readOnly" style="width:100%"></textarea></label>
			<p v-if="note" class="note e pre" role="alert">{{ note }}</p>
			<p v-if="readOnly"><a class="b" :href="back">{{ __("Về danh sách") }}</a></p>
		</section>
		<template v-if="d" #act>
			<p>{{ __("Mẫu lệnh quyết định AI soạn gì. Đổi xong nên soạn thử một dịch vụ.") }}</p>
			<div class="bs"><a class="b" :href="back">{{ __("Về danh sách") }}</a><button type="button" class="b p" :disabled="busy || !changed || !filled" @click="save">{{ __("Lưu thành phiên bản mới") }}</button></div>
		</template>
	</NcScreen>
</template>

<script>
import { computed, reactive, ref } from "vue";
import NcScreen from "../../components/NcScreen.vue";
import { call, getDoc } from "../../api.js";
import { useLoad, toastNext } from "../../load.js";
import { __ } from "../../i18n.js";

const PARTS = [["system_prompt", "Lệnh hệ thống", 8], ["user_prompt", "Lệnh người dùng", 12], ["output_schema", "Cấu trúc kết quả (JSON)", 10]];
// qt.ai/<mẫu lệnh> (SCR-DSK-029; FR-AI-014, NORM-115 T14): sửa mẫu lệnh = phiên bản mới, giữ bản cũ.
export default {
	name: "PromptVersion",
	components: { NcScreen },
	props: { arg: { type: String, required: true }, back: { type: String, default: "#qt.ai" }, readOnly: Boolean },
	setup(props) {
		const text = reactive({});
		const busy = ref(false);
		const note = ref("");
		const { state, data: d, error, reload } = useLoad(async () => {
			const doc = await getDoc("NC Prompt Template", props.arg);
			PARTS.forEach(([k]) => (text[k] = doc[k] || ""));
			return doc;
		});
		return {
			state, d, error, reload, text, busy, note, PARTS, __,
			changed: computed(() => !!d.value && PARTS.some(([k]) => text[k] !== (d.value[k] || ""))),
			filled: computed(() => PARTS.every(([k]) => (text[k] || "").trim())),
			save: async () => {
				busy.value = true;
				note.value = "";
				try {
					const r = await call("normcore.api.ai.new_prompt_version", { template_code: d.value.template_code, ...text });
					toastNext(__("Đã tạo và dùng phiên bản {0}", [r.version]));
					location.hash = "#qt.ai/" + encodeURIComponent(r.name);
				} catch (e) {
					note.value = (e.messages && e.messages.join("\n")) || e.message;
				} finally {
					busy.value = false;
				}
			},
		};
	},
};
</script>
