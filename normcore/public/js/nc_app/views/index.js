// Bảng màn hình → thành phần. Màn hình chưa có ở đây hiện NcState "đang hoàn thiện" (TD mục 4).
import BsServices from "./clinical/BsServices.vue";
import BsProcedures from "./clinical/BsProcedures.vue";
import TkApprove from "./clinical/TkApprove.vue";
import TkCompare from "./clinical/TkCompare.vue";
import TkReview from "./clinical/TkReview.vue";
import NcHome from "./finance/NcHome.vue";
import TcExplain from "./finance/TcExplain.vue";
import TcRuns from "./finance/TcRuns.vue";
import TcNormLock from "./finance/TcNormLock.vue";
import NcList from "../components/NcList.vue";
import NcReport from "../components/NcReport.vue";
import KsAudit from "./audit/KsAudit.vue";

export const VIEWS = {
	"bs.viec": { component: BsServices },
	"bs.ds": { component: BsProcedures },
	"gd.ds": { component: BsProcedures, props: { initial: "Đã ban hành" } },
	"tk.duyet": { component: TkApprove, props: { waitState: "Chờ trưởng khoa duyệt" } },
	"hd.td": { component: TkApprove, props: { titleText: "Thẩm định", approveAction: "Thông qua", waitState: "Chờ hội đồng thẩm định" } },
	"gd.qd": { component: TkApprove, props: { titleText: "Cần quyết định", approveAction: "Ban hành", waitState: "Chờ ban hành" } },
	"tk.ss": { component: TkCompare },
	"tk.rs": { component: TkReview },
	"tc.nay": { component: NcHome, props: { title: "Hôm nay", sub: "Việc chờ và số dịch vụ theo bước của chuỗi." } },
	"gd.tq": { component: NcHome, props: { title: "Toàn viện", sub: "Số dịch vụ theo bước của chuỗi trong toàn viện." } },
	"tc.tg.thieu": { component: NcReport, props: { report: "NC Missing Data", title: "Dữ liệu còn thiếu", sub: "Những gì còn thiếu trước khi tính giá." } },
	"tv.thieu": { component: NcReport, props: { report: "NC Missing Data", title: "Dữ liệu còn thiếu", sub: "Những gì còn thiếu trước khi tính giá." } },
	"tc.ds.cp": { component: NcReport, props: { report: "NC Reconciliation", title: "Đối soát chi phí", sub: "Nhập mã lần tính giá để xem.", fields: [["costing_run", "Lần tính giá"]] } },
	"tc.ds.vc": { component: NcReport, props: { report: "NC Physical Reconciliation", title: "Đối soát vật chất và sản lượng", sub: "Nhập mã lần tính giá để xem.", fields: [["costing_run", "Lần tính giá"]] } },
	"tc.tg.ss": { component: NcReport, props: { report: "NC Costing Run Comparison", title: "So hai lần tính", sub: "Chọn hai lần tính giá.", fields: [["base_run", "Lần tính gốc"], ["other_run", "Lần tính so"]] } },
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
	"tc.tg.kq": { component: TcRuns },
	"tc.kh": { component: TcNormLock },
	"dd.kq": { component: NcReport, props: { report: "NC Time Study Result", title: "Kết quả bấm giờ", sub: "Nhập dịch vụ và khoa để xem kết quả.", fields: [["technical_service", "Dịch vụ"], ["department", "Khoa"]] } },
	"bs.kq": { component: NcReport, props: { report: "NC Time Study Result", title: "Kết quả bấm giờ", sub: "Nhập dịch vụ và khoa để xem kết quả.", fields: [["technical_service", "Dịch vụ"], ["department", "Khoa"]] } },
	"tk.kq": { component: NcReport, props: { report: "NC Time Study Result", title: "Kết quả bấm giờ", sub: "Nhập dịch vụ và khoa để xem kết quả.", fields: [["technical_service", "Dịch vụ"], ["department", "Khoa"]] } },
	"tv.bg": { component: NcReport, props: { report: "NC Time Study Result", title: "Kết quả bấm giờ", sub: "Nhập dịch vụ và khoa để xem kết quả.", fields: [["technical_service", "Dịch vụ"], ["department", "Khoa"]] } },
	"ks.nk": { component: KsAudit },
};
