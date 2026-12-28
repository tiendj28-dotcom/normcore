<template>
	<header class="top">
		<a class="brand" href="#chon" :aria-label="__('Chọn vai')">NormCore</a>
		<nav v-if="persona" :aria-label="persona.label">
			<a
				v-for="[id, label] in persona.nav"
				:key="id"
				:href="'#' + id"
				:aria-current="id === screen ? 'page' : null"
				>{{ __(label) }}</a
			>
		</nav>
		<a class="who" href="#chon">{{ persona ? __(persona.label) + ": " : "" }}{{ boot.full_name }}</a>
	</header>
</template>

<script>
import { __ } from "../i18n.js";

export default {
	name: "NcTopBar",
	props: { persona: { type: Object, default: null }, screen: { type: String, default: "" }, boot: { type: Object, required: true } },
	setup: () => ({ __ }),
};
</script>
