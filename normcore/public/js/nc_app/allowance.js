// Chữ hiện của phụ cấp phẫu thuật, thủ thuật, phụ cấp trực (FEAT-040).
import { __ } from "./i18n.js";

export const PER_CASE = "PER_CASE";
export const ROLE = { CHINH: "Chính", PHU: "Phụ", GIUP_VIEC: "Giúp việc" };
export const perCase = (l) => !!l && l.labor_basis === PER_CASE;
// Câu hiện ngay khi chọn nhóm tự chủ (AMD-ND192-01 mục 8); trùng chữ với normcore/costing/allowance.py GROUP_NOTE.
export const groupNote = (g) =>
	["Nhóm 1", "Nhóm 2"].includes(g) ? __("Nhóm 1, 2: đơn vị tự quyết mức chi phẫu thuật, thủ thuật theo quy chế chi tiêu nội bộ") : ["Nhóm 3", "Nhóm 4"].includes(g) ? __("Nhóm 3, 4: mức chi phẫu thuật, thủ thuật không vượt Nghị định 192/2026/NĐ-CP") : "";
