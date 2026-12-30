<template>
	<div>
		<NcRolePicker v-if="screen === 'chon'" :cards="boot.persona_cards" @logout="logout" />
		<NcBusinessMap v-else-if="screen === 'ban-do'" />
		<NcHelp v-else-if="screen === 'tro-giup'" :persona-key="arg" :personas="boot.personas" />
		<template v-else>
			<NcTopBar :persona="navPersona" :screen="screen" :boot="boot" />
			<NcData v-if="screen === 'du-lieu'" :key="arg" :arg="arg" />
			<component :is="view.component" v-else-if="allowed && view" :key="view.keep ? screen : screen + arg" v-bind="{ ...(view.props || {}), readOnly: viewOnly || !!view.readOnly, arg }" />
			<main v-else class="cols">
				<NcState v-if="!allowed" state="perm" />
				<NcState v-else state="wip" />
			</main>
			<div v-if="toastText" class="toast on" role="status">{{ toastText }}</div>
			<NcConfirm v-if="leaving" :title="__('Còn nội dung chưa lưu')" :ok-label="__('Rời đi, bỏ phần chưa lưu')" :cancel-label="__('Ở lại')" :consequence="__('Rời màn hình này thì mất nội dung chưa lưu: {0}.', [leaving.parts.join(', ')])" @close="leaving = null" @ok="leave" />
		</template>
	</div>
</template>

<script>
import { ref, computed, watch, onMounted, onBeforeUnmount } from "vue";
import NcTopBar from "./components/NcTopBar.vue";
import NcState from "./components/NcState.vue";
import NcConfirm from "./components/NcConfirm.vue";
import NcRolePicker from "./views/NcRolePicker.vue";
import NcBusinessMap from "./views/NcBusinessMap.vue";
import NcData from "./views/NcData.vue";
import NcHelp from "./views/NcHelp.vue";
import { VIEWS } from "./views/index.js";
import { recordOf } from "./routes.js";
import { toastText, onNavigate, guardLeave, unsavedNow } from "./load.js";
import { __ } from "./i18n.js";

const read = () => (location.hash || "").replace(/^#/, "").split("/")[0];
const readArg = () => decodeURIComponent((location.hash || "").replace(/^#/, "").split("/").slice(1).join("/"));

export default {
	name: "NcApp",
	components: { NcTopBar, NcState, NcConfirm, NcRolePicker, NcBusinessMap, NcHelp, NcData },
	setup() {
		const boot = window.nc_boot.boot;
		const screen = ref(read());
		const arg = ref(readArg());
		const go = (s) => {
			location.hash = "#" + s;
		};
		const leaving = ref(null); // { hash, parts }: chỗ định tới khi còn nội dung chưa lưu
		let here = location.hash;
		const leave = () => {
			const { hash } = leaving.value;
			leaving.value = null;
			guardLeave(null);
			location.hash = hash;
		};
		const onHash = () => {
			const parts = location.hash === here ? [] : unsavedNow();
			if (parts.length) {
				leaving.value = { hash: location.hash, parts };
				return history.replaceState(null, "", location.pathname + location.search + here); // giữ nguyên màn đang soạn
			}
			here = location.hash;
			const before = screen.value;
			screen.value = read();
			arg.value = readArg();
			onNavigate(); // thông báo nổi tắt khi đổi màn hình (NORM-115 G47)
			if (!screen.value) return go(start());
			if (!(before === screen.value && VIEWS[before] && VIEWS[before].keep)) window.scrollTo(0, 0);
		};
		// Một vai: vào thẳng màn hình đầu (UI mục 1); nhiều vai: chọn vai.
		// Mở từ email (?mo=<loại>:<mã>, core/notify.record_url): vào màn của bản ghi rồi bỏ tham số khỏi địa chỉ.
		function start() {
			const [, doctype, name] = (new URLSearchParams(location.search).get("mo") || "").match(/^([^:]+):(.+)$/) || [];
			if (doctype) {
				history.replaceState(null, "", location.pathname);
				const at = recordOf(doctype, name);
				if (at) return at.slice(1);
			}
			return boot.personas.length === 1 ? boot.personas[0].home : "chon";
		}
		onMounted(() => {
			window.addEventListener("hashchange", onHash);
			onHash();
		});
		onBeforeUnmount(() => window.removeEventListener("hashchange", onHash));
		const persona = computed(() => boot.personas.find((p) => p.key === screen.value.split(".")[0]) || null);
		// Màn của vai khác mà quyền cho mở (boot.screens): thanh trên giữ menu của vai vừa dùng.
		const extra = computed(() => (persona.value ? null : (boot.screens || []).find((s) => s.id === (screen.value === "bs.xem" ? "bs.ds" : screen.value)) || null));
		const last = ref(null);
		watch(persona, (p) => p && (last.value = p), { immediate: true });
		const navPersona = computed(() => persona.value || last.value || (boot.personas.length === 1 ? boot.personas[0] : null));
		const logout = async () => {
			await fetch("/api/method/logout", { method: "POST", credentials: "same-origin", headers: { "X-Frappe-CSRF-Token": window.nc_boot.csrf_token } });
			location.href = "/login?redirect-to=" + encodeURIComponent(location.pathname); // đăng nhập lại thì về đúng giao diện này
		};
		return { boot, screen, arg, toastText, leaving, leave, __, view: computed(() => VIEWS[screen.value] || null), persona, navPersona, viewOnly: computed(() => boot.read_only || (!!extra.value && (extra.value.read_only || screen.value === "bs.xem")) || !!(persona.value && persona.value.view_only)), allowed: computed(() => !!persona.value || !!extra.value || boot.read_only), logout };
	},
};
</script>
