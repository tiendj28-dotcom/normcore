// Bảng màn hình → thành phần. Màn hình chưa có ở đây hiện NcState "đang hoàn thiện" (TD mục 4).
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
import NcList from "../components/NcList.vue";
import NcReport from "../components/NcReport.vue";
import KsAudit from "./audit/KsAudit.vue";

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
	"gd.tq": { component: NcHome, props: { title: "Toàn viện", sub: "Số dịch vụ theo bước của chuỗi trong toàn viện." } },
	"tc.tg.thieu": { component: NcReport, props: { report: "NC Missing Data", title: "Dữ liệu còn thiếu", sub: "Những gì còn thiếu trước khi tính giá." } },
	"tv.thieu": { component: NcReport, props: { report: "NC Missing Data", title: "Dữ liệu còn thiếu", sub: "Những gì còn thiếu trước khi tính giá." } },
	"tc.ds.cp": { component: NcReport, props: { report: "NC Reconciliation", title: "Đối soát chi phí", sub: "Chọn lần tính giá để xem.", fields: [["costing_run", "Lần tính giá", "text", { doctype: "NC Costing Run", titleField: "title" }]] } },
	"tc.ds.vc": { component: NcReport, props: { report: "NC Physical Reconciliation", title: "Đối soát vật chất và sản lượng", sub: "Chọn lần tính giá để xem.", fields: [["costing_run", "Lần tính giá", "text", { doctype: "NC Costing Run", titleField: "title" }]] } },
	"tc.tg.ss": { component: NcReport, props: { report: "NC Costing Run Comparison", title: "So hai lần tính", sub: "Chọn hai lần tính giá.", fields: [["base_run", "Lần tính gốc", "text", { doctype: "NC Costing Run", titleField: "title" }], ["other_run", "Lần tính so", "text", { doctype: "NC Costing Run", titleField: "title" }]] } },
	"nl.hs": { component: NcReport, props: { report: "NC Compliance Expiry", title: "Hồ sơ tuân thủ thiết bị", sub: "Hạn hồ sơ của thiết bị.", fields: [["as_of", "Tính đến ngày", "date"]] } },
	"xn.ht": { component: NcList, props: { doctype: "NC Test System", title: "Hệ thống xét nghiệm", sub: "Máy và hệ thống xét nghiệm của khoa.", columns: [["test_system_code", "Mã"], ["technical_service", "Dịch vụ"], ["department", "Khoa"], ["main_equipment", "Máy chính"], ["status", "Trạng thái"], ["volume_share_pct", "Tỷ lệ sản lượng (%)", "num"]] } },
	"nl.tb": { component: NcList, props: { doctype: "NC Equipment", title: "Thiết bị và phòng", sub: "Thiết bị của khoa; đơn giá tham khảo tính ở server.", columns: [["equipment_name", "Thiết bị"], ["department", "Khoa"], ["acquisition_mode", "Hình thức có máy"], ["allocation_basis", "Căn cứ phân bổ"]] } },
	"nl.mh": { component: NcList, props: { doctype: "NC Item", title: "Mặt hàng và đơn giá", sub: "Danh mục vật tư, hóa chất.", columns: [["item_name", "Mặt hàng"], ["item_type", "Loại"], ["uom", "Đơn vị"], ["is_active", "Đang dùng", "check"], ["billed_separately", "Thu riêng", "check"]] } },
	"vb.dm": { component: NcList, props: { doctype: "NC Technical Service", title: "Danh mục kỹ thuật", sub: "Dịch vụ kỹ thuật theo chuyên khoa.", columns: [["service_name", "Dịch vụ"], ["specialty", "Chuyên khoa"], ["is_active", "Đang dùng", "check"]] } },
	"qt.mau": { component: NcList, props: { doctype: "NC Norm Template", title: "Mẫu định mức", sub: "Mẫu định mức cận lâm sàng.", columns: [["template_code", "Mã mẫu"], ["cls_group", "Nhóm"], ["is_active", "Đang dùng", "check"]] } },
	"tc.dv.ts": { component: NcList, props: { doctype: "NC Costing Parameter Set", title: "Bộ tham số", sub: "Bộ tham số tính giá; sửa ở Desk (bộ đã dùng cho lần tính khóa không sửa được).", columns: [["title", "Tên bộ"], ["effective_from", "Hiệu lực từ", "date"]] } },
	"tc.dv.sl": { component: NcList, props: { doctype: "NC Service Volume", title: "Sản lượng và phân bổ", sub: "Sản lượng theo dịch vụ, khoa, kịch bản.", columns: [["fiscal_year", "Năm"], ["technical_service", "Dịch vụ"], ["department", "Khoa"], ["scenario", "Kịch bản"], ["volume", "Sản lượng", "num"]] } },
	"tc.tg.gt": { component: TcExplain, props: { screen: "tc.tg.gt" } },
	"tk.gt": { component: TcExplain, props: { screen: "tk.gt" } },
	"ks.gt": { component: TcExplain, props: { screen: "ks.gt" } },
	"tc.gia.pa": { component: PriceProposal, props: { screen: "tc.gia.pa" } },
	"tk.pa": { component: PriceProposal, props: { screen: "tk.pa" } },
	"gd.pa": { component: PriceProposal, props: { screen: "gd.pa" } },
	"tc.tg.kq": { component: TcRuns },
	"tc.kh": { component: TcNormLock },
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
	"vb.tv": { component: NcList, props: { doctype: "NC Legal Document", title: "Thư viện văn bản", sub: "Văn bản pháp lý và hướng dẫn chuyên môn.", columns: [["doc_number", "Số hiệu"], ["title", "Tên văn bản"], ["doc_type", "Loại"], ["issue_date", "Ngày ban hành", "date"], ["validity_status", "Hiệu lực"]] } },
	"xn.cl": { component: XnQcPlan },
	"xn.nk": { component: NcList, props: { doctype: "NC EQA Program", title: "Chương trình ngoại kiểm", sub: "Chương trình ngoại kiểm theo khoa.", columns: [["eqa_code", "Mã"], ["program_name", "Chương trình"], ["provider", "Đơn vị tổ chức"], ["department", "Khoa"], ["rounds_per_year", "Số vòng mỗi năm", "num"], ["annual_fee", "Phí mỗi năm", "num"]] } },
	"tc.gia.tc": { component: NcList, props: { doctype: "NC Benchmark Price", title: "Giá tham chiếu", sub: "Giá của cơ sở khác dùng để so sánh.", columns: [["service_name_raw", "Tên dịch vụ ghi nhận"], ["technical_service", "Dịch vụ"], ["facility", "Cơ sở"], ["price", "Giá", "num"], ["status", "Trạng thái"], ["effective_date", "Hiệu lực", "date"]] } },
	"tv.gtc": { component: NcList, props: { doctype: "NC Benchmark Price", title: "Giá tham chiếu", sub: "Giá của cơ sở khác dùng để so sánh.", columns: [["service_name_raw", "Tên dịch vụ ghi nhận"], ["technical_service", "Dịch vụ"], ["facility", "Cơ sở"], ["price", "Giá", "num"], ["status", "Trạng thái"], ["effective_date", "Hiệu lực", "date"]] } },
	"qt.nd": { component: NcList, props: { doctype: "NC Department", title: "Khoa và người dùng", sub: "Khoa, trưởng khoa; gán người dùng ở Desk.", columns: [["department_code", "Mã"], ["department_name", "Khoa"], ["department_type", "Loại"], ["head_user", "Trưởng khoa"], ["is_active", "Đang dùng", "check"]] } },
	"tc.dv.kt": { component: NcList, props: { doctype: "NC Accounting Import", title: "Số liệu kế toán", sub: "Các lần nhập số liệu kế toán.", columns: [["fiscal_year", "Năm"], ["accounting_regime", "Chế độ"], ["status", "Trạng thái"], ["line_count", "Số dòng", "num"], ["total_amount", "Tổng", "num"], ["error_count", "Dòng lỗi", "num"]] } },
	"qt.ai": { component: NcList, props: { doctype: "NC Prompt Template", title: "AI và mẫu lệnh", sub: "Mẫu lệnh gửi AI; khóa API không hiện ở đây.", columns: [["template_code", "Mẫu"], ["version", "Phiên bản", "num"], ["is_active", "Đang dùng", "check"]] } },
	"qt.vt": { component: NcRoles },
	"tc.gia.ss": { component: PriceCompare },
	"tc.gia.xh": { component: ExportOptions },
	"tc.dv.cls": { component: NcList, props: { doctype: "NC Test System Volume", title: "Cận lâm sàng và xuất kho", sub: "Sản lượng cận lâm sàng theo hệ thống xét nghiệm.", columns: [["fiscal_year", "Năm"], ["test_system", "Hệ thống xét nghiệm"], ["technical_service", "Dịch vụ"], ["department", "Khoa"], ["scenario", "Kịch bản"], ["patient_results", "Kết quả người bệnh", "num"], ["iqc_tests", "Nội kiểm", "num"], ["calibration_tests", "Chuẩn máy", "num"]] } },
	"vb.ax": { component: NcList, props: { doctype: "NC Legal Document", title: "Ánh xạ hướng dẫn", sub: "Văn bản hướng dẫn quy trình; xác nhận ánh xạ từng mục làm ở Desk.", columns: [["doc_number", "Số hiệu"], ["title", "Tên văn bản"], ["is_procedure_guideline", "Hướng dẫn quy trình", "check"], ["validity_status", "Hiệu lực"]] } },
	"tc.tg.dn": { component: TcSensitivity },
	"ks.nk": { component: KsAudit },
};
