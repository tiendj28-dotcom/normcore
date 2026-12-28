// Gọi API whitelisted và API chuẩn của Frappe có kiểm quyền. Không ghi thẳng CSDL (AMD-NORM114-01).
export class NcError extends Error {
	constructor(message, kind) {
		super(message);
		this.kind = kind; // "perm" | "error"
	}
}

const boot = () => window.nc_boot || {};

function serverMessage(data) {
	try {
		const arr = JSON.parse(data._server_messages || "[]");
		const m = arr.map((x) => JSON.parse(x).message).filter(Boolean);
		if (m.length) return m.join(" ").replace(/<[^>]+>/g, "");
	} catch (e) {
		/* dùng thông báo mặc định bên dưới */
	}
	return data.exception ? String(data.exception).split(":").slice(1).join(":").trim() : "";
}

export async function call(method, args) {
	const res = await fetch("/api/method/" + method, {
		method: "POST",
		credentials: "same-origin",
		headers: {
			"Content-Type": "application/json",
			Accept: "application/json",
			"X-Frappe-CSRF-Token": boot().csrf_token || "",
		},
		body: JSON.stringify(args || {}),
	});
	let data = {};
	try {
		data = await res.json();
	} catch (e) {
		/* thân rỗng */
	}
	if (res.ok) return data.message;
	const perm = res.status === 403 || (data.exc_type || "") === "PermissionError";
	throw new NcError(serverMessage(data) || res.statusText, perm ? "perm" : "error");
}

export const getList = (doctype, filters, fields, extra) =>
	call("frappe.client.get_list", { doctype, filters, fields, limit_page_length: 500, ...(extra || {}) });
export const getDoc = (doctype, name) => call("frappe.client.get", { doctype, name });
export const save = (doc) => call("frappe.client.save", { doc });
export const setValue = (doctype, name, fieldname, value) =>
	call("frappe.client.set_value", { doctype, name, fieldname, value });
export const runReport = (report_name, filters) =>
	call("frappe.desk.query_report.run", { report_name, filters: filters || {} });
