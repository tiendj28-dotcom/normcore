// Tải tệp lên thành File riêng tư, trả địa chỉ tệp (nhập Excel, số liệu kế toán).
import { NcError } from "./api.js";
import { __ } from "./i18n.js";

export async function uploadPrivate(file) {
	const fd = new FormData();
	fd.append("file", file, file.name);
	fd.append("is_private", "1");
	const r = await fetch("/api/method/upload_file", { method: "POST", credentials: "same-origin", headers: { "X-Frappe-CSRF-Token": window.nc_boot.csrf_token }, body: fd });
	if (!r.ok) throw new NcError(__("Không tải được tệp lên"), "error");
	return (await r.json()).message.file_url;
}
