<template>
	<div>
		<NcRolePicker v-if="screen === 'chon'" :personas="boot.personas" @logout="logout" />
		<NcBusinessMap v-else-if="screen === 'ban-do'" />
		<template v-else>
			<NcTopBar :persona="persona" :screen="screen" :boot="boot" />
			<main class="cols">
				<NcState v-if="!allowed" state="perm" />
				<NcState v-else state="wip" :desk-url="'/app'" />
			</main>
		</template>
	</div>
</template>

<script>
import { ref, computed, onMounted, onBeforeUnmount } from "vue";
import NcTopBar from "./components/NcTopBar.vue";
import NcState from "./components/NcState.vue";
import NcRolePicker from "./views/NcRolePicker.vue";
import NcBusinessMap from "./views/NcBusinessMap.vue";

const read = () => (location.hash || "").replace(/^#/, "").split("/")[0];

export default {
	name: "NcApp",
	components: { NcTopBar, NcState, NcRolePicker, NcBusinessMap },
	setup() {
		const boot = window.nc_boot.boot;
		const screen = ref(read());
		const go = (s) => {
			location.hash = "#" + s;
		};
		const onHash = () => {
			screen.value = read();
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
		return { boot, screen, persona, allowed: computed(() => !!persona.value), logout };
	},
};
</script>
