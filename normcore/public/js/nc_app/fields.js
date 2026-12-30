// Quy tắc trường của NcForm (NORM-115 T14): số người dùng gõ, điều kiện hiện, trường còn thiếu.
import { num } from "./format.js";

const NUMERIC = ["Int", "Float", "Currency", "Percent"];
export const isNumber = (f) => NUMERIC.includes(f.fieldtype);

// "1.500.000" là một triệu rưỡi; "0.125" và "0,125" là số thập phân. Không đọc được thì NaN.
export function readNumber(v) {
	if (typeof v === "number") return v;
	const t = String(v == null ? "" : v).replace(/\s/g, "");
	return /^-?[1-9]\d{0,2}(\.\d{3})+(,\d+)?$/.test(t) ? num(t.replace(/\./g, "")) : num(t);
}
// Số từ máy chủ → chữ trong ô nhập: dấu phẩy thập phân, tiền có dấu chấm hàng nghìn.
export function writeNumber(f, v) {
	if (v == null || v === "") return "";
	const [int, dec] = String(v).split(".");
	return (f.money ? int.replace(/\B(?=(\d{3})+(?!\d))/g, ".") : int) + (dec && +dec ? "," + dec : "");
}

// Điều kiện `depends_on` lấy từ định nghĩa DocType của ứng dụng (cùng cú pháp với Desk).
export function check(expr, doc) {
	if (!expr) return true;
	if (!expr.startsWith("eval:")) return !!+doc[expr] || (isNaN(doc[expr]) && !!doc[expr]);
	try {
		return !!new Function("doc", "return (" + expr.slice(5) + ")")(doc);
	} catch (e) {
		return true;
	}
}
export const visible = (f, doc) => (f.depends_on || []).every((x) => check(x, doc));
export const required = (f, doc) => !!f.reqd || (!!f.mandatory_depends_on && check(f.mandatory_depends_on, doc));

// Điều kiện của ô chọn liên kết theo các ô khác trên form (NORM-115 T62), như `set_query` của Desk.
export function linkFilters(f, doc) {
	const out = { ...(f.filters || {}) };
	for (const [target, from] of Object.entries(f.link_by || {})) if (doc[from]) out[target] = doc[from];
	for (const [when, filters] of f.filters_when || []) if (check(when, doc)) Object.assign(out, filters);
	return Object.keys(out).length ? out : null;
}

// Trường bắt buộc còn trống và số không đọc được, theo thứ tự trên form.
export function problems(fields, doc, where = "") {
	const out = [];
	for (const f of fields) {
		if (!f.editable || !visible(f, doc)) continue;
		const v = doc[f.fieldname];
		if (f.fieldtype === "Table") {
			if (required(f, doc) && !v.length) out.push(where + f.label);
			v.forEach((row, i) => out.push(...problems(f.columns, row, f.label + " " + (i + 1) + ": ")));
		} else if (f.fieldtype === "Check") continue;
		else if (v == null || v === false || String(v).trim() === "") required(f, doc) && out.push(where + f.label);
		else if (isNumber(f) && isNaN(readNumber(v))) out.push(where + f.label);
	}
	return out;
}

// Ô mật khẩu: để trống thì giữ khóa đang lưu (null), `false` là xóa khóa ("").
const cast = (f, v) => (f.fieldtype === "Password" ? (v === false ? "" : v || null) : isNumber(f) ? (v === "" || v == null ? null : readNumber(v)) : v === undefined ? null : v);
export function payload(fields, doc) {
	const out = {};
	for (const f of fields) {
		if (!f.editable) continue;
		out[f.fieldname] = f.fieldtype === "Table" ? doc[f.fieldname].map((r) => ({ ...(r.name ? { name: r.name } : {}), ...payload(f.columns, r) })) : cast(f, doc[f.fieldname]);
	}
	return out;
}
export function toInput(fields, values) {
	const out = {};
	for (const f of fields) {
		const v = values[f.fieldname];
		if (f.fieldtype === "Table") out[f.fieldname] = (v || []).map((r) => ({ name: r.name, ...toInput(f.columns, r) }));
		else out[f.fieldname] = isNumber(f) ? writeNumber(f, v) : v == null ? "" : v;
	}
	return out;
}
export function blankRow(columns) {
	return toInput(columns, Object.fromEntries(columns.map((c) => [c.fieldname, c.default || ""])));
}
