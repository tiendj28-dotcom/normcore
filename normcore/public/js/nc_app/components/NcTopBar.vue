<template>
	<header class="top">
		<a class="brand" href="#chon" :aria-label="__('Chọn vai')">NormCore</a>
		<nav v-if="persona" :aria-label="persona.label">
			<a
				v-for="[id, label] in persona.nav"
				:key="id"
				:href="'#' + id"
				:aria-current="current(id, label) ? 'page' : null"
				>{{ __(label) }}</a
			>
		</nav>
		<a class="who" href="#chon">{{ persona ? __(persona.label) + ": " : "" }}{{ boot.full_name }}</a>
	</header>
	<nav v-if="subItems.length" class="sub" :aria-label="__('Mục con')" style="display:flex;flex-wrap:wrap;gap:4px;padding:0 24px;min-height:40px;align-items:center;background:var(--bar-2, #2b3a47)">
		<a v-for="id in subItems" :key="id" :href="'#' + id" :aria-current="id === screen ? 'page' : null" :style="{ color: '#fff', padding: '8px 12px', textDecoration: 'none', borderBottom: id === screen ? '3px solid var(--acc, #2a9d8f)' : '3px solid transparent', fontWeight: id === screen ? 600 : 400 }">{{ __(SUB_LABEL[id] || id) }}</a>
	</nav>
</template>

<script>
import { computed } from "vue";
import { __ } from "../i18n.js";
import { SUB_LABEL } from "../screens.js";

export default {
	name: "NcTopBar",
	props: { persona: { type: Object, default: null }, screen: { type: String, default: "" }, boot: { type: Object, required: true } },
	setup(props) {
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
		return { __, SUB_LABEL, subItems, current };
	},
};
</script>
