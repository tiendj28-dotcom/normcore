// NORM-98 (NFR-LOC-001): định dạng số, tiền, ngày theo cấu hình hệ thống. Chỉ đổi chuỗi hiển thị, không đổi giá trị lưu.
frappe.provide("normcore.fmt");

// Số chữ số lẻ khi HIỂN THỊ tiền, theo Currency.number_format (VND "#.###" → 0). null = để Frappe tự quyết.
normcore.fmt.currency_decimals = (currency) => {
	const cur = currency || (frappe.boot.sysdefaults || {}).currency;
	if (!cur) return null;
	const nf = frappe.model.get_value(":Currency", cur, "number_format");
	if (!nf) return null;
	return get_number_format_info(nf).precision;
};

// Chuỗi thuần "1.970 đ". Không HTML.
normcore.fmt.money = (v, currency) => {
	const cur = currency || (frappe.boot.sysdefaults || {}).currency;
	return format_currency(v ?? 0, cur, normcore.fmt.currency_decimals(cur));
};

// Chuỗi thuần; trống → "—"; digits bỏ trống = số chữ số lẻ thực của v (0..6).
normcore.fmt.num = (v, digits) => {
	if (v === null || v === undefined || v === "") return "—";
	const n = Number(v);
	if (digits === undefined || digits === null) {
		const frac = (String(+n.toFixed(6)).split(".")[1] || "").length;
		return format_number(n, null, frac);
	}
	return format_number(n, null, digits);
};

// dd/mm/yyyy theo System Settings; trống → "".
normcore.fmt.date = (d) => (d ? frappe.datetime.str_to_user(d) : "");

// Bọc formatter Currency: tiền hiện theo số chữ số lẻ của Currency (VND: 0), độ chính xác lưu/nhập giữ nguyên.
(function () {
	const orig = frappe.form.formatters.Currency;
	frappe.form.formatters.Currency = function (value, df, options, doc) {
		const d = normcore.fmt.currency_decimals(frappe.meta.get_field_currency(df || {}, doc));
		if (d === null || d === undefined) return orig.call(this, value, df, options, doc);
		return orig.call(this, value, Object.assign({}, df, { precision: d }), options, doc);
	};
})();

// format_currency(v) gọi thiếu currency/decimals (ví dụ form Giá tham chiếu): mặc định theo tiền tệ site và số lẻ của Currency.
(function () {
	const orig = window.format_currency;
	window.format_currency = function (v, currency, decimals) {
		const cur = currency || (frappe.boot.sysdefaults || {}).currency;
		if (decimals === undefined || decimals === null) {
			const d = normcore.fmt.currency_decimals(cur);
			if (d !== null && d !== undefined) decimals = d;
		}
		return orig.call(this, v, cur, decimals);
	};
})();
