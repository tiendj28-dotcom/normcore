<template>
	<div>
		<header class="band">
			<div class="tt">
				<h1>{{ title }}</h1>
				<p v-if="sub">{{ sub }}</p>
			</div>
			<span v-if="readOnly" class="tag">{{ __("Chỉ đọc") }}</span>
			<slot name="stats" />
		</header>
		<NcState v-if="state !== 'ok'" :state="state" :message="error || emptyText" @retry="$emit('retry')" />
		<main v-else class="cols"><slot /></main>
		<div v-if="state === 'ok' && (!readOnly || showAct) && $slots.act" class="wrapact"><div class="act"><slot name="act" /></div></div>
	</div>
</template>

<script>
import NcState from "./NcState.vue";
import { __ } from "../i18n.js";

// Khung một màn hình: dải tiêu đề, thân, thanh hành động (ẩn khi chỉ đọc).
export default {
	name: "NcScreen",
	components: { NcState },
	props: {
		title: { type: String, required: true },
		sub: { type: String, default: "" },
		state: { type: String, default: "ok" },
		error: { type: String, default: "" },
		emptyText: { type: String, default: "" },
		readOnly: { type: Boolean, default: false },
		showAct: { type: Boolean, default: false }, // còn việc làm được dù nội dung chỉ đọc (Rút lại)
	},
	emits: ["retry"],
	setup: () => ({ __ }),
};
</script>
