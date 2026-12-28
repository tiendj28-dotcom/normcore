// Nạp dữ liệu cho một màn hình và quy về 5 trạng thái của NcState (UI mục 3).
import { ref, onMounted, watch } from "vue";
import { NcError } from "./api.js";

export function useLoad(fetcher, deps) {
	const state = ref("loading");
	const data = ref(null);
	const error = ref("");
	async function load() {
		state.value = "loading";
		try {
			data.value = await fetcher();
			state.value = "ok";
		} catch (e) {
			error.value = e.message || "";
			state.value = e instanceof NcError && e.kind === "perm" ? "perm" : "error";
		}
	}
	onMounted(load);
	if (deps) watch(deps, load);
	return { state, data, error, reload: load };
}

// Thông báo nổi (UI mục 1): role="status", 4,2 giây.
export const toastText = ref("");
let timer = 0;
export function toast(text) {
	toastText.value = text;
	clearTimeout(timer);
	timer = setTimeout(() => (toastText.value = ""), 4200);
}
