// Bảng màn hình → thành phần. Màn hình chưa có ở đây hiện NcState "đang hoàn thiện" (TD mục 4).
import BsServices from "./clinical/BsServices.vue";
import BsProcedures from "./clinical/BsProcedures.vue";
import TkApprove from "./clinical/TkApprove.vue";
import TkReview from "./clinical/TkReview.vue";
import NcHome from "./finance/NcHome.vue";
import KsAudit from "./audit/KsAudit.vue";

export const VIEWS = {
	"bs.viec": { component: BsServices },
	"bs.ds": { component: BsProcedures },
	"gd.ds": { component: BsProcedures, props: { initial: "Đã ban hành" } },
	"tk.duyet": { component: TkApprove },
	"tk.rs": { component: TkReview },
	"tc.nay": { component: NcHome, props: { title: "Hôm nay", sub: "Việc chờ và số dịch vụ theo bước của chuỗi." } },
	"gd.tq": { component: NcHome, props: { title: "Toàn viện", sub: "Số dịch vụ theo bước của chuỗi trong toàn viện." } },
	"ks.nk": { component: KsAudit },
};
