// Câu cảnh báo cho hộp xác nhận (NORM-115 G34). Chỉ ghép chữ từ dữ liệu server, không tính tiền.
import { __ } from "./i18n.js";

export function lockWarningLines(w) {
	const out = [];
	if (!w) return out;
	out.push(...(w.not_ready || []));
	if (w.lines_missing_price && w.lines_missing_price.length)
		out.push(__("{0} dòng thiếu đơn giá: {1}", [w.lines_missing_price.length, w.lines_missing_price.map((x) => x.item_label || x.line_id).join(", ")]));
	if (w.steps_without_resources && w.steps_without_resources.length)
		out.push(__("{0} bước chưa có nguồn lực: {1}", [w.steps_without_resources.length, w.steps_without_resources.map((x) => x.step_id).join(", ")]));
	return out;
}
