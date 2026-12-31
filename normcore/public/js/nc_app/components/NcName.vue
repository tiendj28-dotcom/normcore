<template>
	<span class="nc-name"><strong>{{ name || code }}</strong><small v-if="name && code && !maNgauNhien(code)" class="mut"> {{ code }}</small><small v-if="sub" class="mut"> · {{ sub }}</small></span>
</template>

<script>
import { maNgauNhien } from "../format.js";

// Tên trước, mã sau (NORM-115 UI 1.2, 2.2). Không có tên thì hiện mã.
export default {
	name: "NcName",
	props: { name: { type: String, default: "" }, code: { type: String, default: "" }, sub: { type: String, default: "" } },
	setup: () => ({ maNgauNhien }),
};
</script>
