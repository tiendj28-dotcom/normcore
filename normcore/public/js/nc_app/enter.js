// Nhập liền tay như phiếu bấm giờ của Desk (NORM-115 T63): Enter sang ô kế tiếp, ở ô cuối thì lưu; Ctrl+Enter lưu ngay.
const FIELDS = "input:not(:disabled), select:not(:disabled), textarea:not(:disabled)";

export function focusField(el) {
	if (!el) return;
	el.focus();
	if (el.select && el.type !== "checkbox") el.select();
	el.scrollIntoView({ block: "center" });
}

// Gắn vào `@keydown.enter` của <form>. `e.ncNext`: ô chọn đã tự xử lý phím và cho đi tiếp (NcPicker).
export function enterNext(e) {
	if (e.isComposing || (e.defaultPrevented && !e.ncNext) || !e.target.matches("input, select")) return;
	e.preventDefault();
	const form = e.currentTarget;
	const all = [...form.querySelectorAll(FIELDS)];
	const next = e.ctrlKey ? null : all[all.indexOf(e.target) + 1];
	if (next) return focusField(next);
	const save = form.querySelector("button[type=submit]");
	if (save && !save.disabled) form.requestSubmit(save);
}
