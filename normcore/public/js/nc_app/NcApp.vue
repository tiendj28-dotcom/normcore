<template>
	<div>
		<NcRolePicker v-if="screen === 'chon'" :personas="boot.personas" @logout="logout" />
		<NcBusinessMap v-else-if="screen === 'ban-do'" />
		<template v-else>
			<NcTopBar :persona="persona" :screen="screen" :boot="boot" />
			<component :is="view.component" v-if="allowed && view" :key="screen + arg" v-bind="{ ...(view.props || {}), readOnly: boot.read_only, arg }" />
			<main v-else class="cols">
				<NcState v-if="!allowed" state="perm" />
				<NcState v-else state="wip" :desk-url="deskBase()" />
			</main>
			<section v-if="allowed && desk.length" class="card nc-desk" style="margin:12px 24px">
				<h2>{{ __("Làm trên Desk") }}</h2>
				<ul><li v-for="d in desk" :key="d[0]">{{ __(d[0]) }}: <a :href="d[1]" target="_blank" rel="noopener">{{ __("Mở trên Desk") }}</a></li></ul>
			</section>
			<div v-if="toastText" class="toast on" role="status">{{ toastText }}</div>
		</template>
	</div>
</template>

<script>
import { ref, computed, onMounted, onBeforeUnmount } from "vue";
import NcTopBar from "./components/NcTopBar.vue";
import NcState from "./components/NcState.vue";
import NcRolePicker from "./views/NcRolePicker.vue";
import NcBusinessMap from "./views/NcBusinessMap.vue";
import { VIEWS } from "./views/index.js";
import { toastText } from "./load.js";
import { deskLinks } from "./screens.js";
import { __ } from "./i18n.js";
import { deskBase } from "./desk.js";

const read = () => (location.hash || "").replace(/^#/, "").split("/")[0];
const readArg = () => decodeURIComponent((location.hash || "").replace(/^#/, "").split("/").slice(1).join("/"));

export default {
	name: "NcApp",
	components: { NcTopBar, NcState, NcRolePicker, NcBusinessMap },
	setup() {
		const boot = window.nc_boot.boot;
		const screen = ref(read());
		const arg = ref(readArg());
		const go = (s) => {
			location.hash = "#" + s;
		};
		const onHash = () => {
			screen.value = read();
			arg.value = readArg();
			if (!screen.value) return go(start());
			window.scrollTo(0, 0);
		};
		// Một vai: vào thẳng màn hình đầu (UI mục 1); nhiều vai: chọn vai.
		function start() {
			return boot.personas.length === 1 ? boot.personas[0].home : "chon";
		}
		onMounted(() => {
			window.addEventListener("hashchange", onHash);
			onHash();
		});
		onBeforeUnmount(() => window.removeEventListener("hashchange", onHash));
		const persona = computed(() => boot.personas.find((p) => p.key === screen.value.split(".")[0]) || null);
		const logout = async () => {
			await fetch("/api/method/logout", { method: "POST", credentials: "same-origin", headers: { "X-Frappe-CSRF-Token": window.nc_boot.csrf_token } });
			location.href = "/login";
		};
		return { boot, screen, arg, toastText, deskBase, __, desk: computed(() => deskLinks(screen.value, arg.value)), view: computed(() => VIEWS[screen.value] || null), persona, allowed: computed(() => !!persona.value || boot.read_only), logout };
	},
};
</script>
