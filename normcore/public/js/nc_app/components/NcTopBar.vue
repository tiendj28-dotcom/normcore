<template>
	<header class="top">
		<a class="brand" href="#chon" :aria-label="__('Chọn vai')">NormCore</a>
		<button v-if="persona" type="button" class="mbtn" :aria-expanded="menu ? 'true' : 'false'" aria-controls="nc-menu" @click="menu = !menu">☰ {{ __("Menu") }}</button>
		<nav v-if="persona" id="nc-menu" :class="{ open: menu }" :aria-label="persona.label">
			<a v-for="[id, label] in persona.nav" :key="id" :href="'#' + id" :aria-current="current(id, label) ? 'page' : null" @click="menu = false">{{ __(label) }}</a>
		</nav>
		<NcSearch />
		<NcBell />
		<a class="hlp" href="#du-lieu" :aria-current="screen === 'du-lieu' ? 'page' : null">{{ __("Dữ liệu") }}</a>
		<a class="hlp" :href="'#tro-giup' + (persona ? '/' + persona.key : '')">{{ __("Trợ giúp") }}</a>
		<a class="who" href="#chon" :title="(persona ? __(persona.label) + ': ' : '') + boot.full_name">{{ persona ? __(persona.label) + ": " : "" }}{{ boot.full_name }}</a>
	</header>
	<nav v-if="subItems.length" class="sub" :aria-label="__('Mục con')">
		<a v-for="id in subItems" :key="id" :href="'#' + id" :aria-current="id === screen ? 'page' : null">{{ __(SUB_LABEL[id] || id) }}</a>
		<select :value="screen" :aria-label="__('Mục con')" @change="go($event.target.value)"><option v-for="id in subItems" :key="id" :value="id">{{ __(SUB_LABEL[id] || id) }}</option></select>
	</nav>
</template>

<script>
import { computed, ref } from "vue";
import NcSearch from "./NcSearch.vue";
import NcBell from "./NcBell.vue";
import { __ } from "../i18n.js";
import { SUB_LABEL } from "../screens.js";

export default {
	name: "NcTopBar",
	components: { NcSearch, NcBell },
	props: { persona: { type: Object, default: null }, screen: { type: String, default: "" }, boot: { type: Object, required: true } },
	setup(props) {
		const menu = ref(false); // dưới 768px menu chính thu vào nút "Menu" (G23)
		// Nhóm menu con (NORM-115 T8): màn hình đang mở thuộc nhóm nào thì mục chính của nhóm đó được tô.
		const groups = computed(() => (props.persona && props.persona.subnav) || {});
		const groupOf = (id) => Object.keys(groups.value).find((g) => groups.value[g].includes(id)) || null;
		const subItems = computed(() => (groupOf(props.screen) ? groups.value[groupOf(props.screen)] : []));
		const navIds = computed(() => ((props.persona && props.persona.nav) || []).map((n) => n[0]));
		// Màn hình có mục riêng ở menu chính thì chỉ tô mục đó; nếu không, tô mục chính đầu tiên của nhóm.
		const current = (id, label) => {
			if (navIds.value.includes(props.screen)) return id === props.screen;
			return !!groupOf(props.screen) && groupOf(props.screen) === label; // mục chính trùng tên nhóm
		};
		return { __, SUB_LABEL, menu, subItems, current, go: (id) => (location.hash = "#" + id) };
	},
};
</script>
