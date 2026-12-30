<template>
	<section class="card" style="flex:1 1 420px">
		<h2>{{ __("Mức dùng và kết nối") }}</h2>
		<p v-if="u">{{ __("Tháng {0} đã dùng {1} token", [u.month, n0(u.used)]) }}{{ +u.budget ? " " + __("trên hạn mức {0}.", [n0(u.budget)]) : "." }}</p>
		<p v-if="u && u.blocked" class="note w">{{ __("Đã hết hạn mức tháng nên AI tạm ngừng. Tăng hạn mức hoặc chờ tháng sau.") }}</p>
		<p v-if="note" class="note e pre" role="alert">{{ note }}</p>
		<p v-if="msg" class="note" role="status">{{ msg }}</p>
		<div class="bs"><button v-if="!readOnly" type="button" class="b" :disabled="busy" @click="test">{{ busy ? __("Đang thử…") : __("Thử kết nối AI") }}</button><a class="b" href="#qt.ai/nk:">{{ __("Mở nhật ký AI") }}</a></div>
		<p class="mut">{{ __("Thử theo cấu hình đã lưu. Khi bật AI và lưu, hệ thống tự thử kết nối; không kết nối được thì không bật.") }}</p>
	</section>
</template>

<script>
import { onMounted, ref } from "vue";
import { call } from "../../api.js";
import { useWork } from "../../load.js";
import { n0 } from "../../format.js";
import { __ } from "../../i18n.js";

// Dưới form cấu hình AI (SCR-DSK-029, UC-017 bước 4): ai.get_ai_usage, ai.test_connection.
export default {
	name: "AiUsage",
	props: { readOnly: Boolean },
	setup() {
		const u = ref(null);
		const msg = ref("");
		const { busy, note, work } = useWork();
		onMounted(async () => (u.value = await call("normcore.api.ai.get_ai_usage").catch(() => null)));
		return {
			u, msg, busy, note, n0, __,
			test: () =>
				work(async () => {
					msg.value = "";
					const r = await call("normcore.api.ai.test_connection");
					if (!r.ok) throw new Error(__("Không kết nối được AI: {0}", [r.message]));
					msg.value = __("Kết nối AI được, {0} ms", [r.duration_ms]);
				}),
		};
	},
};
</script>
