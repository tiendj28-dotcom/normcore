// SCR-DSK-039 (FEAT-037): báo cáo thiếu dữ liệu của một phạm vi tính giá. Chỉ đọc; chạy được trước khi có lần tính.
const KIND_COLOR = {
	"Lỗi tính giá": "red",
	"Thiếu đơn giá": "red",
	"Thiếu sản lượng": "red",
	"Thiếu bấm giờ": "orange",
	"Thiếu kế hoạch chất lượng": "orange",
	"Thiếu hồ sơ tuân thủ": "orange",
	"Thiếu dữ liệu phụ cấp": "red",
};

const RUN_INPUTS = ["fiscal_year", "volume_scenario", "costing_date", "parameter_set", "price_category"];

function esc(v) {
	return frappe.utils.escape_html(v === null || v === undefined ? "" : String(v));
}

frappe.query_reports["NC Missing Data"] = {
	filters: [
		{
			fieldname: "costing_run",
			label: __("Costing run"),
			fieldtype: "Link",
			options: "NC Costing Run",
			// Chọn lần tính: lấy đầu vào của nó; phạm vi khoa, dịch vụ do máy chủ lấy đúng của lần tính (NORM-115 N3)
			async on_change(report) {
				const run = report.get_filter_value("costing_run");
				if (!run) return report.refresh();
				const { message } = await frappe.db.get_value("NC Costing Run", run, RUN_INPUTS);
				await report.set_filter_value(Object.fromEntries(RUN_INPUTS.map((k) => [k, message[k]])));
			},
		},
		{ fieldname: "fiscal_year", label: __("Fiscal year"), fieldtype: "Int", reqd: 1, default: new Date().getFullYear() },
		{ fieldname: "volume_scenario", label: __("Volume scenario"), fieldtype: "Select", options: "Thực tế 12 tháng\nKế hoạch\nCông suất", default: "Thực tế 12 tháng" },
		{ fieldname: "costing_date", label: __("Costing date"), fieldtype: "Date", default: frappe.datetime.get_today() },
		{ fieldname: "parameter_set", label: __("Parameter set"), fieldtype: "Link", options: "NC Costing Parameter Set", reqd: 1 },
		{ fieldname: "price_category", label: __("Price category"), fieldtype: "Link", options: "NC Price Category", reqd: 1 },
		{ fieldname: "department", label: __("Department"), fieldtype: "Link", options: "NC Department" },
		{ fieldname: "technical_service", label: __("Service"), fieldtype: "Link", options: "NC Technical Service" },
		{
			fieldname: "kind",
			label: __("Missing"),
			fieldtype: "Select",
			options: "\nThiếu đơn giá\nThiếu sản lượng\nThiếu bấm giờ\nThiếu kế hoạch chất lượng\nThiếu hồ sơ tuân thủ\nThiếu dữ liệu phụ cấp\nLỗi tính giá",
		},
	],
	formatter(value, row, column, data, default_formatter) {
		if (data && column.fieldname === "kind") {
			return `<span class="indicator-pill ${KIND_COLOR[data.kind] || "gray"} filterable no-indicator-dot">${esc(data.kind)}</span>`;
		}
		return default_formatter(value, row, column, data);
	},
};
