// Nạp dữ liệu cho một màn hình và quy về 5 trạng thái của NcState (UI mục 3).
import { ref, onBeforeUnmount, onMounted, watch } from "vue";
import { NcError, call } from "./api.js";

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

// Người dùng có quyền thêm bản ghi loại này không: để không hiện nút chắc chắn bị máy chủ từ chối.
export function useCanCreate(doctype) {
	const can = ref(false);
	onMounted(async () => (can.value = !!(await call("normcore.api.nc_data.get_list_spec", { doctype }).catch(() => ({}))).can_create));
	return can;
}

// Một việc ghi: khóa nút khi đang chạy, lỗi hiện ngay trong khối, xong thì báo nổi. Trả false khi lỗi.
export function useWork() {
	const busy = ref(false);
	const note = ref("");
	async function work(fn, done) {
		busy.value = true;
		note.value = "";
		try {
			const r = await fn();
			if (done) toast(typeof done === "function" ? done(r) : done);
			return r == null ? true : r;
		} catch (e) {
			note.value = (e.messages && e.messages.join("\n")) || e.message;
			return false;
		} finally {
			busy.value = false;
		}
	}
	return { busy, note, work };
}

// Việc chạy nền ở máy chủ: hỏi mỗi 3 giây tới khi xong; rời màn hình thì thôi hỏi.
export function useJob() {
	let alive = true;
	onBeforeUnmount(() => (alive = false));
	return async (ask) => {
		while (alive) {
			await new Promise((ok) => setTimeout(ok, 3000));
			if (!alive) break;
			const st = await ask();
			if (["done", "failed", "unknown"].includes(st.status)) return st;
		}
		return null;
	};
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
// Màn hình còn nội dung chưa lưu đăng ký hàm trả tên từng phần; NcApp hỏi trước khi đổi màn hình (N1).
let unsavedOf = null;
export function guardLeave(fn) {
	unsavedOf = fn;
}
export const unsavedNow = () => (unsavedOf ? unsavedOf() : []);

export function onNavigate() {
	const next = queued;
	queued = "";
	if (next) toast(next);
	else toastText.value = "";
}
