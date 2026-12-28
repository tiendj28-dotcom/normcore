// Bảng màn hình → thành phần. Màn hình chưa có ở đây hiện NcState "đang hoàn thiện" (TD mục 4).
import BsServices from "./clinical/BsServices.vue";
import BsProcedures from "./clinical/BsProcedures.vue";
import TkApprove from "./clinical/TkApprove.vue";
import TkCompare from "./clinical/TkCompare.vue";
import TkReview from "./clinical/TkReview.vue";
import NcHome from "./finance/NcHome.vue";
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
	"ks.nk": { component: KsAudit },
};
