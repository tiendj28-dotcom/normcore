// Bảng màn hình → thành phần. Màn hình không có ở đây hiện NcState "wip".
import BsServices from "./clinical/BsServices.vue";
import BsProcedures from "./clinical/BsProcedures.vue";
import TkApprove from "./clinical/TkApprove.vue";
import ReviewView from "./clinical/ReviewView.vue";
import TkCompare from "./clinical/TkCompare.vue";
import TkReview from "./clinical/TkReview.vue";
import NcHome from "./finance/NcHome.vue";
import TcExplain from "./finance/TcExplain.vue";
import PriceProposal from "./finance/PriceProposal.vue";
import TcRuns from "./finance/TcRuns.vue";
import TcNormLock from "./finance/TcNormLock.vue";
import BsNew from "./clinical/BsNew.vue";
import BsDraft from "./clinical/BsDraft.vue";
import DdSheet from "./clinical/DdSheet.vue";
import NormSet from "./clinical/NormSet.vue";
import TimeResult from "./clinical/TimeResult.vue";
import NcImport from "./admin/NcImport.vue";
import NcRoles from "./admin/NcRoles.vue";
import NcSettings from "./admin/NcSettings.vue";
import PriceCompare from "./finance/PriceCompare.vue";
import ExportOptions from "./finance/ExportOptions.vue";
import TcSensitivity from "./finance/TcSensitivity.vue";
import XnQcPlan from "./clinical/XnQcPlan.vue";
import TcAccounting from "./finance/TcAccounting.vue";
import NcList from "../components/NcList.vue";
import NcReport from "../components/NcReport.vue";
import NcRecords from "../components/NcRecords.vue";
import ItemPrices from "./admin/ItemPrices.vue";
import LegalExtra from "./admin/LegalExtra.vue";
import DeptUsers from "./admin/DeptUsers.vue";
import PromptVersion from "./admin/PromptVersion.vue";
import VbMappings from "./admin/VbMappings.vue";
import KsAudit from "./audit/KsAudit.vue";
import Recon from "./finance/Recon.vue";
import SurgeryRates from "./finance/SurgeryRates.vue";
import OncallRates from "./finance/OncallRates.vue";
import ParamCopy from "./finance/ParamCopy.vue";
import BenchPrice from "./finance/BenchPrice.vue";
import BenchFacility from "./finance/BenchFacility.vue";
import EqaExtra from "./clinical/EqaExtra.vue";
import TestSystemExtra from "./clinical/TestSystemExtra.vue";
import ServiceExtra from "./admin/ServiceExtra.vue";
import ComplianceExtra from "./admin/ComplianceExtra.vue";
import StockIssueExtra from "./admin/StockIssueExtra.vue";
import SectionExtra from "./admin/SectionExtra.vue";
import LegalSearch from "./admin/LegalSearch.vue";
import AiUsage from "./admin/AiUsage.vue";
import EquipmentRate from "./admin/EquipmentRate.vue";
import RoomRate from "./admin/RoomRate.vue";
import NcUsers from "./admin/NcUsers.vue";
import NcUserForm from "./admin/NcUserForm.vue";

import { call, getList } from "../api.js";
import { dg } from "../format.js";
import { __ } from "../i18n.js";

const opts = (...list) => list.map((x) => [x, x]);
const ITEM_TYPES = opts("Thuốc", "Hóa chất", "Dịch truyền", "Máu và chế phẩm", "Vật tư tiêu hao", "Vật tư dùng nhiều lần", "Khí y tế", "Tiện ích", "Chất chuẩn", "Vật liệu nội kiểm", "Khác");
const SCENARIOS = opts("Thực tế 12 tháng", "Kế hoạch", "Công suất");
const VALIDITY = opts("Chưa hiệu lực", "Còn hiệu lực", "Hết hiệu lực");
const BENCH_STATUS = opts("Đề xuất", "Đã xác nhận", "Loại bỏ");
// Cột đơn giá nạp một lần cho cả trang danh sách (NORM-115 T12).
const ITEM_PRICE = { label: "Đơn giá hiệu lực", load: (names) => call("normcore.api.item.get_effective_prices", { items: names }), format: (p) => dg(p.unit_price) };
const EQUIPMENT_RATE = { label: "Đơn giá tham khảo", load: (names) => call("normcore.api.equipment.get_indicative_rates", { equipment: names }), format: (r) => dg(r) + "/giờ" };
const COMPLIANCE_CHECK = { label: "Kiểm hạn ngay", method: "normcore.api.compliance.run_compliance_check", done: (r) => __("Đã kiểm hạn: {0} hồ sơ đổi tình trạng, {1} thông báo", [r.updated, r.notified]) };
const AI_TEST = { label: "Thử kết nối AI", method: "normcore.api.ai.test_connection", done: (r) => (r.ok ? __("Kết nối AI được, {0} ms", [r.duration_ms]) : __("Không kết nối được AI: {0}", [r.message])) };

const DEPT = { doctype: "NC Department", titleField: "department_name" };
const SERVICE = { doctype: "NC Technical Service", titleField: "service_name" };
const ACTIVE = [["is_active", "Đang dùng", [[1, "Có"], [0, "Không"]]]];
const STAGE = ["stage", "Tình trạng", [["no_procedure", "Chưa có quy trình"], ["procedure", "Mới có quy trình"], ["norm_locked", "Mới có định mức"], ["costed", "Mới tính giá"], ["price_approved", "Đã duyệt giá"]], (stage, now) => call("normcore.api.home.services_in_stage", { stage, department: now["departments.department"] || null })];
const LEVELS = { LABOR: "Nhân công", LABOR_SURGERY: "Phụ cấp phẫu thuật, thủ thuật", LABOR_ONCALL: "Phụ cấp trực", DRUG_SUPPLY: "Thuốc, vật tư", DEPRECIATION: "Khấu hao", UTILITY: "Điện, nước, tiện ích", MANAGEMENT: "Quản lý chung", EXCLUDED: "Loại trừ" };
const rec = (screen, ...tabs) => ({ component: NcRecords, props: { screen, tabs } });

// Các loại dữ liệu dùng lại ở nhiều màn (NORM-115 T61). `key` của tab đầu không nằm trong địa chỉ.
const PARAMS = { key: "ts", tab: "Bộ tham số", doctype: "NC Costing Parameter Set", label: "bộ tham số", after: ParamCopy, frozenText: "Bộ tham số đã dùng trong lần tính giá đã khóa nên không sửa được. Nhân bản bộ này để sửa.", list: { title: "Bộ tham số", sub: "Bộ tham số tính giá; bộ đã dùng cho lần tính khóa không sửa được.", columns: [["title", "Tên bộ"], ["effective_from", "Hiệu lực từ", "date"]], extra: { label: "Sửa được", load: (names) => call("normcore.api.nc_form.get_frozen", { doctype: "NC Costing Parameter Set", names }), format: (v) => (v ? __("Không, đã dùng cho lần tính khóa") : __("Có")) } } };
const PRICE_CATEGORY = { key: "loai", tab: "Loại giá", doctype: "NC Price Category", label: "loại giá", list: { title: "Loại giá", sub: "Loại giá và cấp phê duyệt.", columns: [["category_name", "Loại giá"], ["approval_authority", "Cấp phê duyệt"], ["include_depreciation", "Có khấu hao", "check"], ["include_accumulation", "Có tích lũy", "check"]] } };
const ALLOWANCE = { key: "pc", tab: "Mức phụ cấp", doctype: "NC Allowance Rate Set", label: "bộ mức phụ cấp", tables: { surgery_rates: SurgeryRates, oncall_rates: OncallRates }, intro: "Mức phụ cấp phẫu thuật, thủ thuật và phụ cấp trực của đơn vị theo quy chế chi tiêu nội bộ. Hai bộ mức nhà nước đã có sẵn, chỉ để tra.", frozenText: "Bộ mức nhà nước nạp sẵn, chỉ đọc.", list: { title: "Mức phụ cấp", sub: "Mức phụ cấp phẫu thuật, thủ thuật và phụ cấp trực: của nhà nước và của đơn vị.", orderBy: "effective_from desc", columns: [["title", "Bộ mức"], ["source", "Nguồn"], ["doc_no", "Số văn bản"], ["effective_from", "Hiệu lực từ", "date"], ["effective_to", "Hiệu lực đến", "date"]] } };
const TECH_SERVICE = { key: "dau", tab: "Dịch vụ kỹ thuật", doctype: "NC Technical Service", label: "dịch vụ kỹ thuật", after: ServiceExtra, intro: "Dịch vụ thuộc danh mục QĐ 2538: chọn chuyên khoa để lọc mã rồi chọn mã, hoặc tìm thẳng mã; chuyên khoa, tên, phân loại, STT chung và mã cũ tự lấy theo danh mục. Dịch vụ ngoài danh mục thì tích ô Ngoài danh mục rồi nhập tên.", list: { title: "Danh mục kỹ thuật", sub: "Dịch vụ kỹ thuật theo chuyên khoa.", columns: [["service_name", "Dịch vụ"], ["service_code", "Mã dịch vụ"], ["specialty", "Chuyên khoa"], ["is_active", "Đang dùng", "check"]], filters: [...ACTIVE, STAGE], extra: { label: "Tình trạng", load: (services) => call("normcore.api.home.get_service_stages", { services }), format: (v) => v.label } } };
const JOB_TITLE = { key: "cd", tab: "Chức danh", doctype: "NC Job Title", label: "chức danh", list: { title: "Chức danh", sub: "Chức danh dùng cho chi phí nhân công.", columns: [["job_title_name", "Chức danh"], ["job_group", "Nhóm"]] } };
const COST_CENTER = { key: "tt", tab: "Trung tâm chi phí", doctype: "NC Cost Center", label: "trung tâm chi phí", list: { title: "Trung tâm chi phí", sub: "Trung tâm chi phí theo sổ kế toán.", columns: [["cost_center_name", "Trung tâm chi phí"], ["center_type", "Loại"]] } };
const EQUIPMENT_TYPE = { key: "ltb", tab: "Loại thiết bị", doctype: "NC Equipment Type", label: "loại thiết bị", list: { title: "Loại thiết bị", sub: "Loại nào bắt buộc có hồ sơ kiểm định, hiệu chuẩn.", columns: [["type_name", "Loại thiết bị"], ["compliance_required", "Bắt buộc có hồ sơ", "check"]] } };
const SPECIALTY = { key: "ck", tab: "Chuyên khoa", doctype: "NC Specialty", label: "chuyên khoa", list: { title: "Chuyên khoa", sub: "Chuyên khoa của dịch vụ kỹ thuật.", columns: [["specialty_name", "Chuyên khoa"]] } };
const BENCH_BULK = [
	{ label: "Xác nhận", confirm: "Giá đã xác nhận được dùng để so sánh. Chỉ xác nhận khi đã đối chiếu tài liệu nguồn.", method: "normcore.api.benchmark.confirm_prices", done: (n) => __("Đã xác nhận {0} giá", [n]) },
	{ label: "Loại bỏ", confirm: "Giá bị loại bỏ không dùng để so sánh nữa; mở lại được sau.", method: "normcore.api.benchmark.reject_prices", done: (n) => __("Đã loại bỏ {0} giá", [n]) },
	{ label: "Mở lại", method: "normcore.api.benchmark.reopen_prices", done: (n) => __("Đã mở lại {0} giá", [n]) },
];
const BENCH = [
	{ key: "gia", tab: "Giá tham chiếu", doctype: "NC Benchmark Price", label: "giá tham chiếu", after: BenchPrice, list: { title: "Giá tham chiếu", sub: "Giá của cơ sở khác dùng để so sánh; chỉ giá đã xác nhận mới được dùng.", bulk: BENCH_BULK, columns: [["service_name_raw", "Tên dịch vụ ghi nhận"], ["technical_service", "Dịch vụ"], ["facility", "Cơ sở"], ["price", "Giá", "num"], ["status", "Trạng thái"], ["effective_date", "Hiệu lực", "date"]], filters: [["status", "Trạng thái", BENCH_STATUS], ["no_service", "Dịch vụ của bệnh viện", [[1, "Chưa gắn dịch vụ"]], () => getList("NC Benchmark Price", { technical_service: ["is", "not set"] }, ["name"], { limit_page_length: 0 }).then((r) => r.map((x) => x.name))]] } },
	{ key: "cs", tab: "Cơ sở tham chiếu", doctype: "NC Benchmark Facility", label: "cơ sở tham chiếu", after: BenchFacility, list: { title: "Cơ sở tham chiếu", sub: "Cơ sở y tế có giá dùng để so sánh; mở một cơ sở để tải phiếu khảo sát hoặc trích bảng giá PDF.", columns: [["facility_name", "Cơ sở"], ["province", "Tỉnh, thành phố"], ["ownership", "Loại hình"], ["facility_level", "Hạng, cấp chuyên môn"]] } },
	{ key: "cpi", tab: "Chỉ số giá", doctype: "NC CPI Index", label: "chỉ số giá", list: { title: "Chỉ số giá", sub: "Chỉ số giá theo tháng, dùng quy giá tham chiếu về cùng thời điểm.", orderBy: "month desc", columns: [["month", "Tháng", "month"], ["index_value", "Chỉ số giá", "num"], ["source", "Nguồn"]] } },
];

export const VIEWS = {
	"bs.viec": { component: BsServices },
	"bs.moi": { component: BsNew },
	"bs.soan": { component: BsDraft },
	"dd.phieu": { component: DdSheet },
	"bs.ds": { component: BsProcedures },
	"gd.ds": { component: BsProcedures, props: { initial: "Đã ban hành", canWithdraw: true } },
	"tk.duyet": { component: TkApprove, props: { waitState: "Chờ trưởng khoa duyệt", proposalScreen: "tk.pa", viewScreen: "tk.xem" } },
	"tk.xem": { component: ReviewView },
	"bs.xem": { component: ReviewView },
	"hd.xem": { component: ReviewView },
	"gd.xem": { component: ReviewView },
	"hd.td": { component: TkApprove, props: { titleText: "Thẩm định", approveAction: "Thông qua", waitState: "Chờ hội đồng thẩm định", council: true, viewScreen: "hd.xem" } },
	"gd.qd": { component: TkApprove, props: { titleText: "Cần quyết định", approveAction: "Ban hành", waitState: "Chờ ban hành", proposalScreen: "gd.pa", viewScreen: "gd.xem" } },
	"tk.ss": { component: TkCompare },
	"tk.rs": { component: TkReview },
	"tc.nay": { component: NcHome, props: { title: "Hôm nay", sub: "Việc chờ và số dịch vụ theo bước của chuỗi." } },
	"gd.tq": { component: NcHome, props: { title: "Toàn viện", sub: "Số dịch vụ theo bước của chuỗi trong toàn viện.", wide: true } },
	"tc.tg.thieu": { component: NcReport, props: { report: "NC Missing Data", title: "Dữ liệu còn thiếu", sub: "Dịch vụ nào còn thiếu đơn giá, sản lượng, bấm giờ, kế hoạch chất lượng, hồ sơ tuân thủ. Chọn một lần tính để lấy sẵn đầu vào, hoặc tự nhập trước khi tạo lần tính.", fromRun: true, preset: { fiscal_year: new Date().getFullYear(), volume_scenario: "Thực tế 12 tháng", kind: "" }, fields: [["fiscal_year", "Năm", "number"], ["volume_scenario", "Kịch bản sản lượng", "select", null, SCENARIOS], ["costing_date", "Ngày tính giá", "date"], ["parameter_set", "Bộ tham số", "", { doctype: "NC Costing Parameter Set", titleField: "title" }], ["price_category", "Loại giá", "", { doctype: "NC Price Category", titleField: "category_name" }], ["department", "Khoa", "", DEPT], ["technical_service", "Dịch vụ", "", SERVICE], ["kind", "Loại thiếu", "select", null, [["", "Tất cả"], ...opts("Thiếu đơn giá", "Thiếu sản lượng", "Thiếu bấm giờ", "Thiếu kế hoạch chất lượng", "Thiếu hồ sơ tuân thủ", "Thiếu dữ liệu phụ cấp")]]] } },
	"tc.ds.cp": { component: Recon },
	"tc.ds.vc": { component: Recon, props: { physical: true } },
	"tc.tg.ss": { component: NcReport, props: { report: "NC Costing Run Comparison", title: "So hai lần tính", sub: "Chọn hai lần tính giá.", fields: [["base_run", "Lần tính gốc", "text", { doctype: "NC Costing Run", titleField: "title" }], ["other_run", "Lần tính so", "text", { doctype: "NC Costing Run", titleField: "title" }], ["technical_service", "Dịch vụ", "", SERVICE], ["only_changed", "Hiện dịch vụ", "select", null, [[1, "Chỉ dịch vụ có chênh lệch"], [0, "Tất cả dịch vụ"]]]], preset: { only_changed: 1 } } },
	"nl.hs": { component: NcRecords, props: { screen: "nl.hs", tabs: [{ key: "dau", tab: "Hồ sơ", doctype: "NC Equipment Compliance", label: "hồ sơ tuân thủ", after: ComplianceExtra, action: COMPLIANCE_CHECK, list: { title: "Hồ sơ tuân thủ thiết bị", sub: "Kiểm định, hiệu chuẩn, kiểm xạ của từng thiết bị.", columns: [["equipment", "Thiết bị"], ["record_type", "Loại hồ sơ"], ["department", "Khoa"], ["performed_on", "Ngày làm", "date"], ["expiry_date", "Hết hạn", "date"], ["status", "Tình trạng"]], filters: [["status", "Tình trạng", opts("Còn hạn", "Sắp hết hạn", "Hết hạn")]] } }, { key: "han", tab: "Báo cáo hạn", component: NcReport, props: { report: "NC Compliance Expiry", title: "Hồ sơ tuân thủ thiết bị", sub: "Hạn hồ sơ của thiết bị.", fields: [["as_of", "Tính đến ngày", "date"], ["department", "Khoa", "", DEPT], ["status", "Tình trạng", "select", null, [["", "Tất cả"], ...opts("Hết hạn", "Sắp hết hạn", "Thiếu hồ sơ còn hạn")]]], preset: { status: "" } } }] } },
	"xn.ht": { component: NcRecords, props: { screen: "xn.ht", tabs: [{ key: "dau", doctype: "NC Test System", label: "hệ thống xét nghiệm", after: TestSystemExtra, list: { title: "Hệ thống xét nghiệm", sub: "Máy và hệ thống xét nghiệm của khoa.", columns: [["technical_service", "Dịch vụ"], ["department", "Khoa"], ["main_equipment", "Máy chính"], ["status", "Trạng thái"], ["volume_share_pct", "Tỷ lệ sản lượng (%)", "num"]], filters: [["status", "Trạng thái", [["Đang dùng", "Đang dùng"], ["Ngừng dùng", "Ngừng dùng"]]]] } }] } },
	"nl.tb": { component: NcRecords, props: { screen: "nl.tb", tabs: [{ key: "dau", doctype: "NC Equipment", tab: "Thiết bị", label: "thiết bị", after: EquipmentRate, list: { title: "Thiết bị và phòng", sub: "Thiết bị của khoa; đơn giá tham khảo tính theo hôm nay.", columns: [["equipment_name", "Thiết bị"], ["department", "Khoa"], ["acquisition_mode", "Hình thức có máy"], ["allocation_basis", "Căn cứ phân bổ"]], extra: EQUIPMENT_RATE } }, { key: "phong", tab: "Phòng", doctype: "NC Room", label: "phòng", after: RoomRate, list: { title: "Thiết bị và phòng", sub: "Phòng và chi phí hạ tầng của khoa.", columns: [["room_name", "Phòng"], ["department", "Khoa"], ["area_m2", "Diện tích (m²)", "num"], ["annual_infrastructure_cost", "Chi phí hạ tầng mỗi năm", "num"], ["available_hours_per_year", "Giờ dùng được mỗi năm", "num"]] } }, EQUIPMENT_TYPE] } },
	"nl.mh": { component: NcRecords, props: { screen: "nl.mh", tabs: [{ key: "dau", doctype: "NC Item", tab: "Mặt hàng", label: "mặt hàng", after: ItemPrices, list: { title: "Mặt hàng và đơn giá", sub: "Danh mục vật tư, hóa chất.", columns: [["item_name", "Mặt hàng"], ["item_type", "Loại"], ["uom", "Đơn vị"], ["is_active", "Đang dùng", "check"], ["billed_separately", "Thu riêng", "check"]], filters: [["item_type", "Loại", ITEM_TYPES], ["is_active", "Đang dùng", [[1, "Có"], [0, "Không"]]]], extra: ITEM_PRICE } }, { key: "gia", tab: "Đơn giá", doctype: "NC Item Price", label: "đơn giá", intro: "Đơn giá đã xác minh thì không sửa được nội dung: chuyển về Chưa xác minh trước. Xác minh cần tệp chứng từ.", list: { title: "Mặt hàng và đơn giá", sub: "Đơn giá theo chứng từ và ngày hiệu lực.", columns: [["item", "Mặt hàng"], ["unit_price", "Đơn giá", "num"], ["price_source", "Nguồn"], ["valid_from", "Hiệu lực từ", "date"], ["valid_to", "Đến ngày", "date"], ["verification_status", "Xác minh"]], filters: [["verification_status", "Xác minh", opts("Chưa xác minh", "Đã xác minh")]] } }] } },
	"vb.dm": rec("vb.dm",
		TECH_SERVICE,
		{ key: "qd", tab: "Danh mục QĐ 2538", doctype: "NC Technique Catalog", label: "kỹ thuật trong danh mục", create: false, list: { title: "Danh mục QĐ 2538", sub: "Danh mục kỹ thuật của Bộ Y tế, chỉ để tra.", orderBy: "name asc", columns: [["technique_name", "Kỹ thuật"], ["chapter", "Chương"], ["moh_stt", "STT chung"], ["legacy_codes", "Mã TT 43/21"], ["pttt_class", "Phân loại PTTT"]] } },
		SPECIALTY),
	"qt.mau": { component: NcRecords, props: { screen: "qt.mau", tabs: [{ key: "dau", doctype: "NC Norm Template", label: "mẫu định mức", intro: "Mẫu có sẵn của Hóa sinh, Miễn dịch chưa bật dùng: rà các khoản mục rồi mới bật Đang dùng.", list: { title: "Mẫu định mức", sub: "Mẫu định mức cận lâm sàng.", columns: [["template_code", "Mã mẫu"], ["cls_group", "Nhóm"], ["is_active", "Đang dùng", "check"]], filters: [["is_active", "Đang dùng", [[1, "Có"], [0, "Không"]]]] } }] } },
	"tc.dv.ts": rec("tc.dv.ts", PARAMS, ALLOWANCE, PRICE_CATEGORY, JOB_TITLE),
	"tc.dv.sl": rec("tc.dv.sl",
		{ key: "sl", tab: "Sản lượng", doctype: "NC Service Volume", label: "sản lượng", list: { title: "Sản lượng", sub: "Sản lượng theo dịch vụ, khoa, kịch bản.", columns: [["technical_service", "Dịch vụ"], ["fiscal_year", "Năm"], ["department", "Khoa"], ["scenario", "Kịch bản"], ["volume", "Sản lượng", "num"]], filters: [["scenario", "Kịch bản", SCENARIOS]] } },
		{ key: "pb", tab: "Quy tắc phân bổ", doctype: "NC Allocation Rule", label: "quy tắc phân bổ", list: { title: "Quy tắc phân bổ", sub: "Loại chi phí nào chia theo tiêu chí nào.", columns: [["rule_name", "Quy tắc"], ["level", "Cấp phân bổ"], ["cost_category", "Loại chi phí", "map", LEVELS], ["driver", "Tiêu chí"], ["cost_center", "Trung tâm chi phí"]] } },
		COST_CENTER,
		{ key: "tc", tab: "Số liệu trung tâm", doctype: "NC Cost Center Driver", label: "số liệu trung tâm chi phí", list: { title: "Số liệu trung tâm chi phí", sub: "Nhân lực, diện tích, doanh thu dùng làm tiêu chí phân bổ.", columns: [["cost_center", "Trung tâm chi phí"], ["fiscal_year", "Năm"], ["headcount", "Số nhân lực", "num"], ["area_m2", "Diện tích (m²)", "num"], ["revenue", "Doanh thu", "num"]] } },
		{ key: "may", tab: "Thời gian chạy máy", doctype: "NC Equipment Usage", label: "thời gian chạy máy", list: { title: "Thời gian chạy máy", sub: "Tổng số phút khai thác của thiết bị trong năm.", columns: [["equipment", "Thiết bị"], ["fiscal_year", "Năm"], ["department", "Khoa"], ["scenario", "Kịch bản"], ["total_minutes", "Tổng số phút", "num"]], filters: [["scenario", "Kịch bản", SCENARIOS]] } }),
	"tc.tg.gt": { component: TcExplain, props: { screen: "tc.tg.gt" } },
	"tk.gt": { component: TcExplain, props: { screen: "tk.gt" } },
	"ks.gt": { component: TcExplain, props: { screen: "ks.gt" } },
	"tc.gia.pa": { component: PriceProposal, props: { screen: "tc.gia.pa" } },
	"tk.pa": { component: PriceProposal, props: { screen: "tk.pa" } },
	"gd.pa": { component: PriceProposal, props: { screen: "gd.pa" } },
	"tc.tg.kq": { component: TcRuns, keep: true },
	"tc.kh": { component: TcNormLock },
	"tc.dm": { component: NormSet, props: { screen: "tc.dm" }, readOnly: true },
	"dd.kq": { component: TimeResult },
	"bs.kq": { component: TimeResult },
	"tk.kq": { component: TimeResult },
	"tv.bg": { component: TimeResult },
	"bs.dm": { component: NormSet, props: { screen: "bs.dm" } },
	"xn.dm": { component: NormSet, props: { screen: "xn.dm" } },
	"tk.dm": { component: NormSet, props: { screen: "tk.dm", confirmMode: true } },
	"qt.xl": { component: NcImport },
	"nl.xl": { component: NcImport },
	"vb.xl": { component: NcImport },
	"tc.xl": { component: NcImport },
	"tv.xl": { component: NcImport },
	"xn.xl": { component: NcImport },
	"qt.ts": { component: NcSettings },
	"vb.tv": { component: NcRecords, props: { screen: "vb.tv", tabs: [{ key: "dau", tab: "Văn bản", doctype: "NC Legal Document", label: "văn bản", after: LegalExtra, intro: "Khai văn bản cũ ở bảng thay thế thì ngày hết hiệu lực của văn bản cũ được cập nhật khi lưu.", list: { title: "Thư viện văn bản", sub: "Văn bản pháp lý và hướng dẫn chuyên môn.", columns: [["doc_number", "Số hiệu"], ["title", "Tên văn bản"], ["doc_type", "Loại"], ["issue_date", "Ngày ban hành", "date"], ["validity_status", "Hiệu lực"], ["index_status", "Chỉ mục"]], filters: [["validity_status", "Hiệu lực", VALIDITY]] } },
		{ key: "muc", tab: "Mục văn bản", doctype: "NC Legal Section", label: "mục văn bản", create: false, after: SectionExtra, list: { title: "Mục văn bản", sub: "Từng mục đã tách khi lập chỉ mục; sửa chữ nhận dạng sai ở đây.", columns: [["heading", "Tiêu đề"], ["section_no", "Số mục"], ["legal_document", "Văn bản"], ["validity_status", "Hiệu lực"]], filters: [["validity_status", "Hiệu lực", VALIDITY]] } },
		{ key: "tim", tab: "Tìm nội dung", component: LegalSearch }] } },
	"xn.cl": { component: XnQcPlan },
	"xn.nk": { component: NcRecords, props: { screen: "xn.nk", tabs: [{ key: "dau", doctype: "NC EQA Program", label: "chương trình ngoại kiểm", after: EqaExtra, list: { title: "Chương trình ngoại kiểm", sub: "Chương trình ngoại kiểm theo khoa.", columns: [["eqa_code", "Mã"], ["program_name", "Chương trình"], ["provider", "Đơn vị tổ chức"], ["department", "Khoa"], ["rounds_per_year", "Số vòng mỗi năm", "num"], ["annual_fee", "Phí mỗi năm", "num"]] } }] } },
	"tc.gia.tc": rec("tc.gia.tc", ...BENCH),
	"tv.gtc": rec("tv.gtc", ...BENCH),
	"qt.nd": { component: NcRecords, props: { screen: "qt.nd", tabs: [{ key: "dau", tab: "Khoa", doctype: "NC Department", label: "khoa", after: DeptUsers, list: { title: "Khoa và người dùng", sub: "Khoa, trưởng khoa; gán người dùng vào khoa.", columns: [["department_code", "Mã"], ["department_name", "Khoa"], ["department_type", "Loại"], ["head_user", "Trưởng khoa"], ["is_active", "Đang dùng", "check"]], filters: ACTIVE } }, { key: "tk", tab: "Người dùng", component: NcUsers, detail: NcUserForm, detailNew: true }] } },
	"qt.dm": rec("qt.dm", COST_CENTER, { ...TECH_SERVICE, key: "dv" }, JOB_TITLE, PRICE_CATEGORY, PARAMS, ALLOWANCE, EQUIPMENT_TYPE, SPECIALTY),
	"tc.dv.kt": rec("tc.dv.kt",
		{ key: "sl", tab: "Số liệu kế toán", component: TcAccounting, detail: TcAccounting },
		{ key: "ax", tab: "Ánh xạ tài khoản", doctype: "NC Account Mapping", label: "ánh xạ tài khoản", list: { title: "Ánh xạ tài khoản", sub: "Tài khoản bắt đầu bằng tiền tố nào thì thuộc loại chi phí nào.", columns: [["account_prefix", "Tiền tố tài khoản"], ["accounting_regime", "Chế độ kế toán"], ["cost_category", "Loại chi phí", "map", LEVELS], ["note", "Ghi chú"]] } }),
	"qt.ai": { component: NcRecords, props: { screen: "qt.ai", tabs: [{ key: "dau", tab: "Mẫu lệnh", doctype: "NC Prompt Template", label: "mẫu lệnh", detail: PromptVersion, detailNew: true, action: AI_TEST, list: { title: "AI và mẫu lệnh", sub: "Mẫu lệnh gửi AI; khóa API không hiện ở đây.", columns: [["template_code", "Mẫu"], ["version", "Phiên bản", "num"], ["is_active", "Đang dùng", "check"]], filters: ACTIVE } },
		{ key: "ch", tab: "Cấu hình AI", doctype: "NC AI Settings", label: "Cấu hình AI", single: true, after: AiUsage, confirm: { when: (now, was) => !+now.enabled && !!+was.enabled, title: "Tắt AI", ok: "Tắt AI", text: "Tắt AI thì soạn dự thảo, kiểm nhất quán và mọi gợi ý bằng AI ngừng chạy với toàn bệnh viện. Dữ liệu đã có không đổi." }, intro: "Bật AI, chọn mô hình, nhập khóa. Khóa được mã hóa và không bao giờ hiện lại." },
		{ key: "nk", tab: "Nhật ký AI", doctype: "NC AI Log", label: "lượt gọi AI", create: false, list: { title: "Nhật ký AI", sub: "Mỗi lần gọi AI: ai gọi, để làm gì, tốn bao nhiêu.", orderBy: "creation desc", columns: [["purpose", "Mục đích"], ["user", "Người gọi"], ["status", "Trạng thái"], ["tokens_in", "Token vào", "num"], ["tokens_out", "Token ra", "num"], ["duration_ms", "Thời gian (ms)", "num"]] } }] } },
	"qt.vt": { component: NcRoles },
	"tc.gia.ss": { component: PriceCompare },
	"tc.gia.xh": { component: ExportOptions },
	"tc.dv.cls": rec("tc.dv.cls",
		{ key: "cls", tab: "Sản lượng cận lâm sàng", doctype: "NC Test System Volume", label: "sản lượng cận lâm sàng", list: { title: "Sản lượng cận lâm sàng", sub: "Sản lượng cận lâm sàng theo hệ thống xét nghiệm.", columns: [["test_system", "Hệ thống xét nghiệm"], ["fiscal_year", "Năm"], ["technical_service", "Dịch vụ"], ["department", "Khoa"], ["scenario", "Kịch bản"], ["patient_results", "Kết quả người bệnh", "num"], ["iqc_tests", "Nội kiểm", "num"], ["calibration_tests", "Chuẩn máy", "num"], ["rerun_tests", "Chạy lại", "num"], ["eqa_tests", "Ngoại kiểm", "num"]], filters: [["scenario", "Kịch bản", SCENARIOS]] } },
		{ key: "xk", tab: "Xuất kho thực tế", doctype: "NC Stock Issue Actual", label: "số xuất kho", after: StockIssueExtra, list: { title: "Xuất kho thực tế", sub: "Lượng vật tư, hóa chất xuất kho cho khoa, dùng để đối soát.", columns: [["item", "Mặt hàng"], ["fiscal_year", "Năm"], ["department", "Khoa"], ["issued_qty", "Lượng xuất", "num"]] } }),
	"vb.ax": { component: NcRecords, props: { screen: "vb.ax", tabs: [{ key: "dau", doctype: "NC Legal Document", label: "văn bản", create: false, detail: VbMappings, list: { title: "Ánh xạ hướng dẫn", sub: "Văn bản hướng dẫn quy trình; mở một văn bản để xác nhận ánh xạ từng mục.", columns: [["doc_number", "Số hiệu"], ["title", "Tên văn bản"], ["is_procedure_guideline", "Hướng dẫn quy trình", "check"], ["validity_status", "Hiệu lực"]], filters: [["validity_status", "Hiệu lực", VALIDITY]], base: { is_procedure_guideline: 1 } } }] } },
	"tc.tg.dn": { component: TcSensitivity },
	"ks.nk": { component: KsAudit },
};
