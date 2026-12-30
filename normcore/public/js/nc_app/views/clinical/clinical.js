// Dùng chung cho các màn định mức, bấm giờ (NORM-115 T62).
const f4 = new Intl.NumberFormat("vi-VN", { minimumFractionDigits: 2, maximumFractionDigits: 4 });
// Định lượng: tối đa 4 chữ số thập phân, để 0,0035 không hiện thành 0,00.
export const q4 = (n) => (n == null || n === "" || isNaN(n) ? "—" : f4.format(Number(n)));

// Bộ lọc điền sẵn trên địa chỉ: #màn/<các cặp trường=giá trị>.
export const packArg = (values) => encodeURIComponent(new URLSearchParams(Object.fromEntries(Object.entries(values).filter(([, v]) => v))).toString());
export const readArg = (arg) => Object.fromEntries(new URLSearchParams(arg || ""));

// Bản ghi đang gõ dở trên form (số là chữ kiểu Việt) → số, để hỏi máy chủ số ước tính.
export function liveNumbers(doc, keys, read) {
	const out = { ...doc };
	for (const [k, v] of Object.entries(out)) {
		if (Array.isArray(v)) out[k] = v.map((r) => liveNumbers(r, keys, read));
		else if (keys.includes(k)) out[k] = Number.isNaN(read(v)) ? null : read(v);
	}
	return out;
}
