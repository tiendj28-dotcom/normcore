<template>
	<div>
		<header class="pick">
			<span class="brand">NormCore</span>
			<h1>{{ __("Bạn làm việc với vai trò nào?") }}</h1>
			<p>{{ __("Từ quy trình kỹ thuật tới giá dịch vụ. Mỗi người chỉ thấy phần việc của mình.") }}</p>
		</header>
		<main class="rg5">
			<section v-for="[title, items] in groups" :key="title">
				<h2>{{ __(title) }}</h2>
				<a v-for="[name, desc, screen] in items" :key="screen" class="ro" :href="'#' + screen">
					<b>{{ __(name) }}</b><span>{{ __(desc) }}</span>
				</a>
			</section>
			<p v-if="!groups.length" class="note w">{{ __("Tài khoản này chưa có vai trò Normcore nào. Liên hệ Quản trị.") }}</p>
		</main>
		<p class="foot">
			<a href="#ban-do">{{ __("Bản đồ nghiệp vụ") }}</a> · <a href="/app">{{ __("Mở Desk") }}</a> ·
			<a href="#" @click.prevent="$emit('logout')">{{ __("Đăng xuất") }}</a>
		</p>
	</div>
</template>

<script>
import { NHOM } from "../screens.js";
import { __ } from "../i18n.js";

// Chỉ hiện vai trong boot.personas (ASM-NORM114-03); thẻ nào thuộc vai không mở thì ẩn.
export default {
	name: "NcRolePicker",
	props: { personas: { type: Array, required: true } },
	emits: ["logout"],
	setup: () => ({ __ }),
	computed: {
		groups() {
			const open = new Set(this.personas.map((p) => p.key));
			return NHOM.map(([t, items]) => [t, items.filter((i) => open.has(i[2].split(".")[0]))]).filter(([, i]) => i.length);
		},
	},
};
</script>
