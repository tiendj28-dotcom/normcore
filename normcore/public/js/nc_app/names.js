// Tên hiển thị của bản ghi liên kết (NORM-115 C1: tên trước, mã sau). Không đọc được thì giữ mã.
import { getList } from "./api.js";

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
	legal_document: ["NC Legal Document", "doc_number"],
};

// Tên tiếng Việt của vai trò; mã vai trò giữ nguyên để tra cứu.
export const ROLE_LABEL = { "NC Clinician": "Bác sĩ soạn", "NC Department Head": "Trưởng khoa", "NC Council Member": "Hội đồng chuyên môn", "NC Director": "Giám đốc", "NC Finance": "Tài chính kế toán", "NC Resource Manager": "Quản lý nguồn lực", "NC Document Controller": "Quản lý văn bản", "NC Admin": "Quản trị", "NC Auditor": "Kiểm soát nội bộ", "NC Consultant": "Tư vấn triển khai" };

// Nhãn cấu phần của dòng định mức.
export const COMPONENT_LABEL = { LABOR: "Nhân công", DRUG: "Thuốc, hóa chất", SUPPLY: "Vật tư", EQUIPMENT: "Thiết bị", INFRA: "Phòng, hạ tầng", UTILITY: "Điện, nước, tiện ích" };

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
