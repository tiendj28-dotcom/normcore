// Nạp dữ liệu cho một màn hình và quy về 5 trạng thái của NcState (UI mục 3).
import { ref, onMounted, watch } from "vue";
import { NcError } from "./api.js";

export function useLoad(fetcher, deps) {
	const state = ref("loading");
	const data = ref(null);
	const error = ref("");
	// `quiet`: thay dữ liệu tại chỗ, không về "đang tải", giữ vị trí cuộn (NORM-115 nguyên tắc 5).
	async function load(quiet) {
		if (quiet !== true) state.value = "loading";
		try {
			data.value = await fetcher();
			state.value = "ok";
		} catch (e) {
			error.value = e.message || "";
			state.value = e instanceof NcError && e.kind === "perm" ? "perm" : "error";
		}
	}
	onMounted(() => load());
	if (deps) watch(deps, () => load());
	return { state, data, error, reload: () => load(), refresh: () => load(true) };
}

// Thông báo nổi (UI mục 1): role="status", 4,2 giây; tắt khi đổi màn hình (NORM-115 G47).
export const toastText = ref("");
let timer = 0;
let queued = "";
export function toast(text) {
	toastText.value = text;
	clearTimeout(timer);
	timer = setTimeout(() => (toastText.value = ""), 4200);
}
// Thông báo của việc vừa làm xong rồi chuyển màn: giữ lại tới khi màn mới mở.
export function toastNext(text) {
	queued = text;
}
export function onNavigate() {
	const next = queued;
	queued = "";
	if (next) toast(next);
	else toastText.value = "";
}
