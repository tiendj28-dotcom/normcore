// Định dạng hiển thị (NFR-LOC-001). Chỉ định dạng, không tính toán giá.
const vi = (n, d) =>
	new Intl.NumberFormat("vi-VN", { minimumFractionDigits: d, maximumFractionDigits: d }).format(Number(n));

export const n0 = (n) => (n == null || n === "" || isNaN(n) ? "—" : vi(Math.round(n), 0));
export const n2 = (n) => (n == null || n === "" || isNaN(n) ? "—" : vi(n, 2));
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
