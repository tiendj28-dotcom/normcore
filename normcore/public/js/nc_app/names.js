// Tên hiển thị của bản ghi liên kết (NORM-115 C1: tên trước, mã sau). Không đọc được thì giữ mã.
import { getList } from "./api.js";
import { __ } from "./i18n.js";

export const LINKS = {
	technical_service: ["NC Technical Service", "service_name"],
	department: ["NC Department", "department_name"],
	specialty: ["NC Specialty", "specialty_name"],
	facility: ["NC Benchmark Facility", "facility_name"],
	costing_run: ["NC Costing Run", "title"],
	main_equipment: ["NC Equipment", "equipment_name"],
	head_user: ["User", "full_name"],
	item: ["NC Item", "item_name"],
	equipment: ["NC Equipment", "equipment_name"],
	price_category: ["NC Price Category", "category_name"],
	cost_center: ["NC Cost Center", "cost_center_name"],
	parameter_set: ["NC Costing Parameter Set", "title"],
	user: ["User", "full_name"],
	requested_by: ["User", "full_name"],
	state_rate_set: ["NC Allowance Rate Set", "title"],
	hospital_rate_set: ["NC Allowance Rate Set", "title"],
	legal_document: ["NC Legal Document", "doc_number"],
};

// Tên tiếng Việt của vai trò; mã vai trò giữ nguyên để tra cứu.
export const ROLE_LABEL = { "NC Clinician": "Bác sĩ soạn", "NC Department Head": "Trưởng khoa", "NC Council Member": "Hội đồng chuyên môn", "NC Director": "Giám đốc", "NC Finance": "Tài chính kế toán", "NC Resource Manager": "Quản lý nguồn lực", "NC Document Controller": "Quản lý văn bản", "NC Admin": "Quản trị", "NC Auditor": "Kiểm soát nội bộ", "NC Consultant": "Tư vấn triển khai" };

// Nhãn cấu phần của dòng định mức.
export const COMPONENT_LABEL = { LABOR: "Nhân công", DRUG: "Thuốc, hóa chất", SUPPLY: "Vật tư", EQUIPMENT: "Thiết bị", INFRA: "Phòng, hạ tầng", UTILITY: "Điện, nước, tiện ích" };

// Tên tiếng Việt của loại bản ghi: nhật ký (N15, C12). Loại chưa có trong bảng thì giữ nguyên.
const DOCTYPE_LABEL = {
	"NC Clinical Procedure": "Quy trình kỹ thuật", "NC Review Comment": "Ý kiến thẩm định", "NC Procedure Change Request": "Yêu cầu sửa quy trình", "NC Norm Set": "Bộ định mức", "NC Norm Template": "Mẫu định mức", "NC AI Norm Suggestion": "Đề xuất định mức của AI", "NC Time Study": "Phiếu bấm giờ",
	"NC Costing Run": "Lần tính giá", "NC Service Cost": "Kết quả tính giá dịch vụ", "NC Reconciliation Line": "Dòng đối soát", "NC Costing Parameter Set": "Bộ tham số tính giá", "NC Allowance Rate Set": "Bộ mức phụ cấp", "NC Price Category": "Loại giá", "NC Price Proposal": "Phương án giá", "NC Accounting Import": "Nạp số liệu kế toán", "NC Account Mapping": "Ánh xạ tài khoản", "NC Allocation Rule": "Quy tắc phân bổ", "NC Cost Center": "Trung tâm chi phí", "NC Cost Center Driver": "Số liệu trung tâm chi phí",
	"NC Service Volume": "Sản lượng", "NC Test System Volume": "Sản lượng cận lâm sàng", "NC Stock Issue Actual": "Xuất kho thực tế", "NC Equipment Usage": "Thời gian chạy máy", "NC Item": "Mặt hàng", "NC Item Price": "Đơn giá mặt hàng", "NC Equipment": "Thiết bị", "NC Equipment Type": "Loại thiết bị", "NC Equipment Compliance": "Hồ sơ tuân thủ", "NC Room": "Phòng", "NC Job Title": "Chức danh",
	"NC Test System": "Hệ thống xét nghiệm", "NC QC Plan": "Kế hoạch chất lượng", "NC EQA Program": "Chương trình ngoại kiểm", "NC Benchmark Facility": "Cơ sở tham chiếu", "NC Benchmark Price": "Giá tham chiếu", "NC CPI Index": "Chỉ số giá", "NC Adjustment Suggestion": "Gợi ý điều chỉnh",
	"NC Technical Service": "Dịch vụ kỹ thuật", "NC Technique Catalog": "Danh mục kỹ thuật", "NC Specialty": "Chuyên khoa", "NC Department": "Khoa", "NC Legal Document": "Văn bản", "NC Legal Section": "Mục văn bản", "NC Settings": "Cài đặt Normcore", "NC AI Settings": "Cấu hình AI", "NC AI Log": "Nhật ký AI", "NC Prompt Template": "Mẫu lệnh AI", User: "Người dùng",
};
export const doctypeLabel = (d) => DOCTYPE_LABEL[d] || d || "—";
// Tên kỹ thuật của loại bản ghi nằm trong câu báo lỗi → tên hiện ra (C12).
export const boTenKyThuat = (text) => String(text || "").replace(/\bNC(?: [A-Z][A-Za-z]*)+/g, (d) => (DOCTYPE_LABEL[d] ? `danh mục ${DOCTYPE_LABEL[d]}` : d));

// Giá trị lưu bằng mã của các ô chọn → chữ hiện ra (C12). Giá trị lưu giữ nguyên.
export const OPTION_LABEL = {
	...COMPONENT_LABEL, RESULT: "Kết quả", TUBE: "Ống", BATCH: "Mẻ", DAY: "Ngày", PERIOD: "Kỳ", "NC Item": "Mặt hàng", "NC Equipment": "Thiết bị",
	NONE: "Không tính", ON_COST: "Giá thành × tỷ lệ", ON_PRICE: "Giá thành × tỷ lệ ÷ (1 − tỷ lệ)", ZERO: "Tính bằng 0", CONTINUE: "Tiếp tục tính",
	LABOR_SURGERY: "Phụ cấp phẫu thuật, thủ thuật", LABOR_ONCALL: "Phụ cấp trực", TIME: "Theo thời gian", PER_CASE: "Phụ cấp theo ca", CHINH: "Chính", PHU: "Phụ", GIUP_VIEC: "Giúp việc",
	PD: "Phẫu thuật loại đặc biệt", P1: "Phẫu thuật loại I", P2: "Phẫu thuật loại II", P3: "Phẫu thuật loại III", TD: "Thủ thuật loại đặc biệt", T1: "Thủ thuật loại I", T2: "Thủ thuật loại II", T3: "Thủ thuật loại III",
	DRUG_SUPPLY: "Thuốc, vật tư", DEPRECIATION: "Khấu hao", MANAGEMENT: "Quản lý chung", EXCLUDED: "Không tính vào giá",
	LABOR_MIN: "Phút nhân công", MACHINE_MIN: "Phút máy", VOLUME: "Sản lượng", DIRECT_COST: "Chi phí trực tiếp", REVENUE: "Doanh thu", HEADCOUNT: "Số nhân lực", AREA: "Diện tích",
};
// Mã quy tắc gợi ý điều chỉnh (benchmark/rules.py) → tên hiện ra (C12).
const ADJ_RULE = {
	"BR-ADJ-001": "Hệ số sử dụng thiết bị thấp", "BR-ADJ-002": "Thời gian định mức cao hơn bấm giờ", "BR-ADJ-003": "Có mặt hàng tương đương rẻ hơn", "BR-ADJ-004": "Hao hụt vượt trần",
	"BR-ADJ-005": "Tỷ lệ tích lũy", "BR-ADJ-006": "Dịch vụ thiếu cấu phần", "BR-ADJ-007": "Dữ liệu đã cũ",
};
export const ruleLabel = (v) => (ADJ_RULE[v] ? __(ADJ_RULE[v]) : v);
// Cùng một mã nhưng nghĩa khác ở trường khác.
const FIELD_OPTION = { allowance_class: { NONE: "Không hưởng" } };
export const optionLabel = (v, field) => __((FIELD_OPTION[field] || {})[v] || OPTION_LABEL[v] || v);

export async function nameMap(doctype, field, codes) {
	const uniq = [...new Set(codes.filter(Boolean))];
	if (!uniq.length) return {};
	try {
		const found = await getList(doctype, { name: ["in", uniq] }, ["name", field], { limit_page_length: 0 });
		return Object.fromEntries(found.map((x) => [x.name, x[field]]));
	} catch (e) {
		return {};
	}
}

// Việc chờ của quy trình, bộ định mức mang tiêu đề "<mã dịch vụ> — <mã khoa>": đổi mã thành tên (C1).
export async function withTaskNames(rows) {
	const parts = rows.map((r) => String(r.title || "").split(" — "));
	const [svc, dept] = await Promise.all([
		nameMap("NC Technical Service", "service_name", parts.map((x) => x.length === 2 && x[0])),
		nameMap("NC Department", "department_name", parts.map((x) => x.length === 2 && x[1])),
	]);
	return rows.map((r, i) => (parts[i].length === 2 && svc[parts[i][0]] ? { ...r, title: svc[parts[i][0]] + " · " + (dept[parts[i][1]] || parts[i][1]) } : r));
}

// Gắn `<trường>_label` cho mọi trường liên kết có trong LINKS.
export async function withNames(rows, fields) {
	const use = fields.filter((f) => LINKS[f]);
	const maps = await Promise.all(use.map((f) => nameMap(...LINKS[f], rows.map((r) => r[f]))));
	return rows.map((r) => ({ ...r, ...Object.fromEntries(use.map((f, i) => [f + "_label", maps[i][r[f]] || ""])) }));
}
