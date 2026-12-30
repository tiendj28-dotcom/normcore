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

import { call } from "../api.js";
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

export const VIEWS = {
	"bs.viec": { component: BsServices },
	"bs.moi": { component: BsNew },
	"bs.soan": { component: BsDraft },
	"dd.phieu": { component: DdSheet },
	"bs.ds": { component: BsProcedures },
	"gd.ds": { component: BsProcedures, props: { initial: "Đã ban hành", canWithdraw: true } },
	"tk.duyet": { component: TkApprove, props: { waitState: "Chờ trưởng khoa duyệt", proposalScreen: "tk.pa", viewScreen: "tk.xem" } },
	"tk.xem": { component: ReviewView },
	"hd.xem": { component: ReviewView },
	"gd.xem": { component: ReviewView },
	"hd.td": { component: TkApprove, props: { titleText: "Thẩm định", approveAction: "Thông qua", waitState: "Chờ hội đồng thẩm định", council: true, viewScreen: "hd.xem" } },
	"gd.qd": { component: TkApprove, props: { titleText: "Cần quyết định", approveAction: "Ban hành", waitState: "Chờ ban hành", proposalScreen: "gd.pa", viewScreen: "gd.xem" } },
	"tk.ss": { component: TkCompare },
	"tk.rs": { component: TkReview },
	"tc.nay": { component: NcHome, props: { title: "Hôm nay", sub: "Việc chờ và số dịch vụ theo bước của chuỗi." } },
	"gd.tq": { component: NcHome, props: { title: "Toàn viện", sub: "Số dịch vụ theo bước của chuỗi trong toàn viện.", wide: true } },
	"tc.tg.thieu": { component: NcReport, props: { report: "NC Missing Data", title: "Dữ liệu còn thiếu", sub: "Chọn một lần tính để xem dịch vụ nào còn thiếu đơn giá, sản lượng, bấm giờ, kế hoạch chất lượng, hồ sơ tuân thủ.", fromRun: true } },
	"tc.ds.cp": { component: NcReport, props: { report: "NC Reconciliation", title: "Đối soát chi phí", sub: "Chọn lần tính giá để xem.", fields: [["costing_run", "Lần tính giá", "text", { doctype: "NC Costing Run", titleField: "title" }]] } },
	"tc.ds.vc": { component: NcReport, props: { report: "NC Physical Reconciliation", title: "Đối soát vật chất và sản lượng", sub: "Chọn lần tính giá để xem.", fields: [["costing_run", "Lần tính giá", "text", { doctype: "NC Costing Run", titleField: "title" }]] } },
	"tc.tg.ss": { component: NcReport, props: { report: "NC Costing Run Comparison", title: "So hai lần tính", sub: "Chọn hai lần tính giá.", fields: [["base_run", "Lần tính gốc", "text", { doctype: "NC Costing Run", titleField: "title" }], ["other_run", "Lần tính so", "text", { doctype: "NC Costing Run", titleField: "title" }]] } },
	"nl.hs": { component: NcRecords, props: { screen: "nl.hs", tabs: [{ key: "dau", tab: "Hồ sơ", doctype: "NC Equipment Compliance", label: "hồ sơ tuân thủ", action: COMPLIANCE_CHECK, list: { title: "Hồ sơ tuân thủ thiết bị", sub: "Kiểm định, hiệu chuẩn, kiểm xạ của từng thiết bị.", columns: [["equipment", "Thiết bị"], ["record_type", "Loại hồ sơ"], ["department", "Khoa"], ["performed_on", "Ngày làm", "date"], ["expiry_date", "Hết hạn", "date"], ["status", "Tình trạng"]], filters: [["status", "Tình trạng", opts("Còn hạn", "Sắp hết hạn", "Hết hạn")]] } }, { key: "han", tab: "Báo cáo hạn", component: NcReport, props: { report: "NC Compliance Expiry", title: "Hồ sơ tuân thủ thiết bị", sub: "Hạn hồ sơ của thiết bị.", fields: [["as_of", "Tính đến ngày", "date"]] } }] } },
	"xn.ht": { component: NcRecords, props: { screen: "xn.ht", tabs: [{ key: "dau", doctype: "NC Test System", label: "hệ thống xét nghiệm", list: { title: "Hệ thống xét nghiệm", sub: "Máy và hệ thống xét nghiệm của khoa.", columns: [["technical_service", "Dịch vụ"], ["department", "Khoa"], ["main_equipment", "Máy chính"], ["status", "Trạng thái"], ["volume_share_pct", "Tỷ lệ sản lượng (%)", "num"]], filters: [["status", "Trạng thái", [["Đang dùng", "Đang dùng"], ["Ngừng dùng", "Ngừng dùng"]]]] } }] } },
	"nl.tb": { component: NcRecords, props: { screen: "nl.tb", tabs: [{ key: "dau", doctype: "NC Equipment", tab: "Thiết bị", label: "thiết bị", list: { title: "Thiết bị và phòng", sub: "Thiết bị của khoa; đơn giá tham khảo tính theo hôm nay.", columns: [["equipment_name", "Thiết bị"], ["department", "Khoa"], ["acquisition_mode", "Hình thức có máy"], ["allocation_basis", "Căn cứ phân bổ"]], extra: EQUIPMENT_RATE } }, { key: "phong", tab: "Phòng", doctype: "NC Room", label: "phòng", list: { title: "Thiết bị và phòng", sub: "Phòng và chi phí hạ tầng của khoa.", columns: [["room_name", "Phòng"], ["department", "Khoa"], ["area_m2", "Diện tích (m²)", "num"], ["annual_infrastructure_cost", "Chi phí hạ tầng mỗi năm", "num"], ["available_hours_per_year", "Giờ dùng được mỗi năm", "num"]] } }] } },
	"nl.mh": { component: NcRecords, props: { screen: "nl.mh", tabs: [{ key: "dau", doctype: "NC Item", tab: "Mặt hàng", label: "mặt hàng", after: ItemPrices, list: { title: "Mặt hàng và đơn giá", sub: "Danh mục vật tư, hóa chất.", columns: [["item_name", "Mặt hàng"], ["item_type", "Loại"], ["uom", "Đơn vị"], ["is_active", "Đang dùng", "check"], ["billed_separately", "Thu riêng", "check"]], filters: [["item_type", "Loại", ITEM_TYPES], ["is_active", "Đang dùng", [[1, "Có"], [0, "Không"]]]], extra: ITEM_PRICE } }, { key: "gia", tab: "Đơn giá", doctype: "NC Item Price", label: "đơn giá", intro: "Đơn giá đã xác minh thì không sửa được nội dung: chuyển về Chưa xác minh trước. Xác minh cần tệp chứng từ.", list: { title: "Mặt hàng và đơn giá", sub: "Đơn giá theo chứng từ và ngày hiệu lực.", columns: [["item", "Mặt hàng"], ["unit_price", "Đơn giá", "num"], ["price_source", "Nguồn"], ["valid_from", "Hiệu lực từ", "date"], ["valid_to", "Đến ngày", "date"], ["verification_status", "Xác minh"]], filters: [["verification_status", "Xác minh", opts("Chưa xác minh", "Đã xác minh")]] } }] } },
	"vb.dm": { component: NcRecords, props: { screen: "vb.dm", tabs: [{ key: "dau", doctype: "NC Technical Service", label: "dịch vụ", create: false, intro: "Ở đây chỉ gán khoa thực hiện dịch vụ. Tên, mã và phân loại dịch vụ lấy từ danh mục kỹ thuật.", list: { title: "Danh mục kỹ thuật", sub: "Dịch vụ kỹ thuật theo chuyên khoa.", columns: [["service_name", "Dịch vụ"], ["service_code", "Mã dịch vụ"], ["specialty", "Chuyên khoa"], ["is_active", "Đang dùng", "check"]], filters: [["is_active", "Đang dùng", [[1, "Có"], [0, "Không"]]]] } }] } },
	"qt.mau": { component: NcRecords, props: { screen: "qt.mau", tabs: [{ key: "dau", doctype: "NC Norm Template", label: "mẫu định mức", list: { title: "Mẫu định mức", sub: "Mẫu định mức cận lâm sàng.", columns: [["template_code", "Mã mẫu"], ["cls_group", "Nhóm"], ["is_active", "Đang dùng", "check"]], filters: [["is_active", "Đang dùng", [[1, "Có"], [0, "Không"]]]] } }] } },
	"tc.dv.ts": { component: NcList, props: { doctype: "NC Costing Parameter Set", title: "Bộ tham số", sub: "Bộ tham số tính giá; bộ đã dùng cho lần tính khóa không sửa được.", columns: [["title", "Tên bộ"], ["effective_from", "Hiệu lực từ", "date"]] } },
	"tc.dv.sl": { component: NcList, props: { doctype: "NC Service Volume", title: "Sản lượng và phân bổ", sub: "Sản lượng theo dịch vụ, khoa, kịch bản.", columns: [["fiscal_year", "Năm"], ["technical_service", "Dịch vụ"], ["department", "Khoa"], ["scenario", "Kịch bản"], ["volume", "Sản lượng", "num"]], filters: [["scenario", "Kịch bản", SCENARIOS]] } },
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
	"qt.ts": { component: NcSettings },
	"vb.tv": { component: NcRecords, props: { screen: "vb.tv", tabs: [{ key: "dau", doctype: "NC Legal Document", label: "văn bản", after: LegalExtra, intro: "Khai văn bản cũ ở bảng thay thế thì ngày hết hiệu lực của văn bản cũ được cập nhật khi lưu.", list: { title: "Thư viện văn bản", sub: "Văn bản pháp lý và hướng dẫn chuyên môn.", columns: [["doc_number", "Số hiệu"], ["title", "Tên văn bản"], ["doc_type", "Loại"], ["issue_date", "Ngày ban hành", "date"], ["validity_status", "Hiệu lực"]], filters: [["validity_status", "Hiệu lực", VALIDITY]] } }] } },
	"xn.cl": { component: XnQcPlan },
	"xn.nk": { component: NcRecords, props: { screen: "xn.nk", tabs: [{ key: "dau", doctype: "NC EQA Program", label: "chương trình ngoại kiểm", list: { title: "Chương trình ngoại kiểm", sub: "Chương trình ngoại kiểm theo khoa.", columns: [["eqa_code", "Mã"], ["program_name", "Chương trình"], ["provider", "Đơn vị tổ chức"], ["department", "Khoa"], ["rounds_per_year", "Số vòng mỗi năm", "num"], ["annual_fee", "Phí mỗi năm", "num"]] } }] } },
	"tc.gia.tc": { component: NcList, props: { doctype: "NC Benchmark Price", title: "Giá tham chiếu", sub: "Giá của cơ sở khác dùng để so sánh.", columns: [["service_name_raw", "Tên dịch vụ ghi nhận"], ["technical_service", "Dịch vụ"], ["facility", "Cơ sở"], ["price", "Giá", "num"], ["status", "Trạng thái"], ["effective_date", "Hiệu lực", "date"]], filters: [["status", "Trạng thái", BENCH_STATUS]] } },
	"tv.gtc": { component: NcList, props: { doctype: "NC Benchmark Price", title: "Giá tham chiếu", sub: "Giá của cơ sở khác dùng để so sánh.", columns: [["service_name_raw", "Tên dịch vụ ghi nhận"], ["technical_service", "Dịch vụ"], ["facility", "Cơ sở"], ["price", "Giá", "num"], ["status", "Trạng thái"], ["effective_date", "Hiệu lực", "date"]], filters: [["status", "Trạng thái", BENCH_STATUS]] } },
	"qt.nd": { component: NcRecords, props: { screen: "qt.nd", tabs: [{ key: "dau", doctype: "NC Department", label: "khoa", after: DeptUsers, list: { title: "Khoa và người dùng", sub: "Khoa, trưởng khoa; gán người dùng vào khoa.", columns: [["department_code", "Mã"], ["department_name", "Khoa"], ["department_type", "Loại"], ["head_user", "Trưởng khoa"], ["is_active", "Đang dùng", "check"]], filters: [["is_active", "Đang dùng", [[1, "Có"], [0, "Không"]]]] } }] } },
	"tc.dv.kt": { component: TcAccounting },
	"qt.ai": { component: NcRecords, props: { screen: "qt.ai", tabs: [{ key: "dau", doctype: "NC Prompt Template", label: "mẫu lệnh", create: false, detail: PromptVersion, action: AI_TEST, list: { title: "AI và mẫu lệnh", sub: "Mẫu lệnh gửi AI; khóa API không hiện ở đây.", columns: [["template_code", "Mẫu"], ["version", "Phiên bản", "num"], ["is_active", "Đang dùng", "check"]], filters: [["is_active", "Đang dùng", [[1, "Có"], [0, "Không"]]]] } }] } },
	"qt.vt": { component: NcRoles },
	"tc.gia.ss": { component: PriceCompare },
	"tc.gia.xh": { component: ExportOptions },
	"tc.dv.cls": { component: NcList, props: { doctype: "NC Test System Volume", title: "Cận lâm sàng và xuất kho", sub: "Sản lượng cận lâm sàng theo hệ thống xét nghiệm.", columns: [["fiscal_year", "Năm"], ["test_system", "Hệ thống xét nghiệm"], ["technical_service", "Dịch vụ"], ["department", "Khoa"], ["scenario", "Kịch bản"], ["patient_results", "Kết quả người bệnh", "num"], ["iqc_tests", "Nội kiểm", "num"], ["calibration_tests", "Chuẩn máy", "num"]], filters: [["scenario", "Kịch bản", SCENARIOS]] } },
	"vb.ax": { component: NcRecords, props: { screen: "vb.ax", tabs: [{ key: "dau", doctype: "NC Legal Document", label: "văn bản", create: false, detail: VbMappings, list: { title: "Ánh xạ hướng dẫn", sub: "Văn bản hướng dẫn quy trình; mở một văn bản để xác nhận ánh xạ từng mục.", columns: [["doc_number", "Số hiệu"], ["title", "Tên văn bản"], ["is_procedure_guideline", "Hướng dẫn quy trình", "check"], ["validity_status", "Hiệu lực"]], filters: [["validity_status", "Hiệu lực", VALIDITY]], base: { is_procedure_guideline: 1 } } }] } },
	"tc.tg.dn": { component: TcSensitivity },
	"ks.nk": { component: KsAudit },
};
