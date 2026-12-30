// Tải tệp lên và tải tệp về. Tải lên thành File riêng tư, trả địa chỉ tệp (nhập Excel, số liệu kế toán).
import { NcError, serverMessages } from "./api.js";
import { __ } from "./i18n.js";

export async function uploadPrivate(file) {
	const fd = new FormData();
	fd.append("file", file, file.name);
	fd.append("is_private", "1");
	const r = await fetch("/api/method/upload_file", { method: "POST", credentials: "same-origin", headers: { "X-Frappe-CSRF-Token": window.nc_boot.csrf_token }, body: fd });
	if (!r.ok) throw new NcError(__("Không tải được tệp lên"), "error");
	return (await r.json()).message.file_url;
}

// Tải tệp do API trả về; lỗi của máy chủ thành NcError để hiện ngay trên màn hình thay vì mở trang lỗi.
export async function download(method, args) {
	const r = await fetch("/api/method/" + method, {
		method: "POST",
		credentials: "same-origin",
		headers: { "Content-Type": "application/json", "X-Frappe-CSRF-Token": window.nc_boot.csrf_token },
		body: JSON.stringify(args || {}),
	});
	if (!r.ok) {
		const text = serverMessages(await r.json().catch(() => ({}))).join("\n");
		throw new NcError(text || __("Không tải được tệp"), r.status === 403 ? "perm" : "error");
	}
	const head = r.headers.get("Content-Disposition") || "";
	const name = (head.match(/filename\*=(?:UTF-8'')?([^;]+)/i) || head.match(/filename="?([^";]+)"?/i) || [])[1] || "tai-ve";
	const a = document.createElement("a");
	a.href = URL.createObjectURL(await r.blob());
	a.download = decodeURIComponent(name.trim());
	a.click();
	setTimeout(() => URL.revokeObjectURL(a.href), 10000);
}
