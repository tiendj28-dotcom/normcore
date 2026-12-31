// Định dạng hiển thị (NFR-LOC-001). Chỉ định dạng, không tính toán giá.
const vi = (n, d) =>
	new Intl.NumberFormat("vi-VN", { minimumFractionDigits: d, maximumFractionDigits: d }).format(Number(n));

export const n0 = (n) => (n == null || n === "" || isNaN(n) ? "—" : vi(Math.round(n), 0));
export const n2 = (n) => (n == null || n === "" || isNaN(n) ? "—" : vi(n, 2));
// Số lượng: tối đa 6 chữ số thập phân, bỏ số 0 thừa, để 0,0035 không hiện thành 0,00 (NORM-115 T62).
export const nq = (n) => (n == null || n === "" || isNaN(n) ? "—" : new Intl.NumberFormat("vi-VN", { maximumFractionDigits: 6 }).format(Number(n)));
export const dg = (n) => (n == null || n === "" || isNaN(n) ? "—" : n0(n) + " đ");
export const pc = (n) => (n == null || n === "" || isNaN(n) ? "—" : vi(n, 1) + "%");
export const ngay = (s) => {
	if (!s) return "—";
	const m = String(s).match(/^(\d{4})-(\d{2})-(\d{2})/);
	return m ? `${m[3]}/${m[2]}/${m[1]}` : String(s);
};
export const ngayGio = (s) => {
	if (!s) return "—";
	const m = String(s).match(/^(\d{4})-(\d{2})-(\d{2})[ T](\d{2}):(\d{2})/);
	return m ? `${m[3]}/${m[2]}/${m[1]} ${m[4]}:${m[5]}` : ngay(s);
};
// Số người dùng gõ: dấu phẩy thập phân ("0,13"), chấp nhận cả dấu chấm (NORM-115 G17). Không đọc được thì NaN.
export const num = (v) => {
	if (v == null || v === "") return NaN;
	const t = String(v).trim();
	return Number(t.includes(",") ? t.replace(/\./g, "").replace(",", ".") : t);
};
// Mã yêu cầu, giả định trong câu do máy chủ lưu là của người làm phần mềm: bỏ khi hiện (C12).
export const boMa = (s) => String(s == null ? "" : s).replace(/\s*\([^()]*\b(FR|NFR|ASM|AMD|BR|DI|NORM|FEAT|TBD|REF|ADR|TC|UC)-[^()]*\)/g, "").replace(/(Quy tắc) BR-[\w-]+/g, "$1");
// Mã ngẫu nhiên của Frappe (10 chữ thường và số) không có nghĩa với người dùng.
export const maNgauNhien = (s) => /^(?=.*\d)(?=.*[a-z])[a-z0-9]{10}$/.test(s || "");
export const nk = (n) => (n == null || n === "" || isNaN(n) ? "—" : vi(n, 6)); // hệ số k: 6 chữ số
