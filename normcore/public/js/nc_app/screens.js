import { deskBase } from "./desk.js";
// Dữ liệu tĩnh của /nc: nhóm vai ở màn hình chọn vai và bản đồ nghiệp vụ (NORM-114, TD 2.4 mục 6). Không có số tiền.
export const NHOM = [
  ['Khoa lâm sàng', [['Bác sĩ soạn', 'Soạn quy trình, bóc định mức', 'bs.viec'], ['Điều dưỡng trưởng', 'Bấm giờ từng bước trên máy tính bảng', 'dd.phieu'], ['Trưởng khoa', 'Duyệt quy trình, xác nhận định mức', 'tk.duyet']]],
  ['Khoa xét nghiệm', [['Kỹ thuật viên trưởng', 'Hệ thống máy và định mức một kết quả', 'xn.ht'], ['Kỹ thuật viên trưởng', 'Nội kiểm, chuẩn máy, ngoại kiểm', 'xn.cl']]],
  ['Thẩm định và ban hành', [['Hội đồng chuyên môn', 'Ghi ý kiến theo bước, kết luận', 'hd.td'], ['Giám đốc', 'Ban hành quy trình, phê duyệt giá', 'gd.qd'], ['Giám đốc', 'Tình hình toàn viện', 'gd.tq']]],
  ['Tài chính và nguồn lực', [['Tài chính kế toán', 'Việc trong ngày, nạp số liệu', 'tc.nay'], ['Tài chính kế toán', 'Tính giá, đối soát, giải trình', 'tc.tg.kq'], ['Tài chính kế toán', 'So sánh giá, lập phương án', 'tc.gia.ss'], ['Quản lý nguồn lực', 'Đơn giá, thiết bị, hồ sơ máy', 'nl.mh']]],
  ['Quản lý và kiểm soát', [['Quản lý văn bản', 'Thư viện, danh mục, ánh xạ', 'vb.tv'], ['Quản trị', 'Vai trò, dữ liệu, AI', 'qt.vt'], ['Kiểm soát nội bộ', 'Nhật ký và truy vết', 'ks.nk'], ['Tư vấn triển khai', 'Bấm giờ, giá tham chiếu', 'tv.bg']]]
];

export const BANDO = [
  ['Văn bản và quy trình', [['002', 'Danh sách văn bản', 'vb.tv'], ['003', 'Văn bản và mục, khai báo thay thế', 'vb.tv'], ['004', 'Ánh xạ hướng dẫn', 'vb.ax'], ['005', 'Danh sách dịch vụ', 'bs.viec'], ['006', 'Dịch vụ kỹ thuật', 'vb.dm'], ['007', 'Danh sách quy trình', 'bs.ds'], ['008', 'Yêu cầu soạn dự thảo', 'bs.moi'], ['009', 'Trình soạn quy trình', 'bs.soan'], ['010', 'Thẩm định, duyệt, ban hành', 'hd.td'], ['011', 'So sánh phiên bản', 'tk.ss'], ['012', 'Hàng đợi rà soát', 'tk.rs']]],
  ['Định mức', [['013', 'Bộ định mức', 'bs.dm'], ['014', 'Lưới định mức, xác nhận và khóa', 'tc.kh'], ['015', 'Phiếu bấm giờ', 'dd.phieu'], ['016', 'Kết quả bấm giờ', 'dd.kq']]],
  ['Giá thành', [['017', 'Mặt hàng và đơn giá', 'nl.mh'], ['018', 'Thiết bị và phòng', 'nl.tb'], ['019', 'Bộ tham số', 'tc.dv.ts'], ['020', 'Nhập số liệu kế toán', 'tc.dv.kt'], ['021', 'Sản lượng và phân bổ', 'tc.dv.sl'], ['022', 'Lần tính giá', 'tc.tg.kq'], ['023', 'Bảng giải trình dịch vụ', 'tc.tg.gt'], ['024', 'Bảng đối soát', 'tc.ds.cp']]],
  ['So sánh và phương án giá', [['025', 'Giá tham chiếu', 'tc.gia.tc'], ['026', 'Bàn so sánh giá', 'tc.gia.ss'], ['027', 'Phương án giá', 'tc.gia.pa'], ['028', 'Xuất hồ sơ', 'tc.gia.xh']]],
  ['Cận lâm sàng', [['032', 'Hệ thống xét nghiệm', 'xn.ht'], ['033', 'Kế hoạch chất lượng', 'xn.cl'], ['034', 'Chương trình ngoại kiểm', 'xn.nk'], ['035', 'Hồ sơ tuân thủ thiết bị', 'nl.hs'], ['036', 'Báo cáo hạn hồ sơ', 'nl.hs'], ['037', 'Sản lượng cận lâm sàng, xuất kho', 'tc.dv.cls'], ['038', 'Đối soát vật chất và sản lượng', 'tc.ds.vc'], ['039', 'Báo cáo thiếu dữ liệu', 'tc.tg.thieu'], ['040', 'Phân tích độ nhạy', 'tc.tg.dn'], ['041', 'Mẫu định mức', 'qt.mau']]],
  ['Trang chủ và quản trị', [['001', 'Trang chủ, việc cần làm', 'tc.nay'], ['029', 'Cấu hình AI và mẫu lệnh', 'qt.ai'], ['030', 'Nhật ký', 'ks.nk'], ['031', 'Khoa, người dùng, tham số', 'qt.nd'], ['', 'Nhập dữ liệu từ Excel', 'qt.xl'], ['', 'Vai trò và quyền', 'qt.vt'], ['', 'Định mức một kết quả xét nghiệm', 'xn.dm'], ['', 'So hai lần tính giá', 'tc.tg.ss'], ['', 'Thu hồi quy trình', 'gd.ds'], ['', 'Tổng quan toàn viện', 'gd.tq']]]
];

// Hành động chưa làm trong /nc: mỗi màn hình có nút "Mở trên Desk" tới đúng form/trang (ASM-NORM114-14).
// `{arg}` là phần sau dấu / của hash; không có thì dùng danh sách của DocType.
const D = (slug) => ["@/" + slug + "/{arg}", "@/" + slug];
export const DESK = {
	"bs.moi": [["Nhờ AI soạn", "", "@/nc-clinical-procedure", "new"]],
	"bs.soan": [["Sửa bước, nguồn lực, trích dẫn, gợi ý AI, kiểm nhất quán", ...D("nc-clinical-procedure")]],
	"bs.ds": [["Tạo phiên bản mới, sao chép, tải PDF/DOCX", "", "@/nc-clinical-procedure"]],
	"bs.dm": [["Tạo bộ, sao chép, phiên bản mới, xuất, gợi ý liên kết", ...D("nc-norm-set")]],
	"tk.dm": [["Xem đầy đủ bộ định mức", ...D("nc-norm-set")]],
	"dd.kq": [["Lọc theo phiếu", "", "@/nc-time-study"]],
	"bs.kq": [["Lọc theo phiếu", "", "@/nc-time-study"]],
	"tk.kq": [["Lọc theo phiếu", "", "@/nc-time-study"]],
	"xn.dm": [["Gợi ý định mức AI", ...D("nc-norm-set")]],
	"xn.ht": [["Sửa hệ thống xét nghiệm", "", "@/nc-test-system"]],
	"xn.nk": [["Sửa chương trình ngoại kiểm", "", "@/nc-eqa-program"]],
	"hd.td": [["Ý kiến theo bước", "", "@/nc-clinical-procedure"]],
	"tc.dv.ts": [["Sửa bộ tham số", "", "@/nc-costing-parameter-set"]],
	"tc.dv.sl": [["Sửa sản lượng, phân bổ", "", "@/nc-service-volume"]],
	"tc.dv.kt": [["Sửa dòng, ánh xạ lại, nạp lại, Chốt", ...D("nc-accounting-import")]],
	"tc.dv.cls": [["Nạp, sửa sản lượng cận lâm sàng", "", "@/nc-test-system-volume"]],
	"tc.tg.gt": [["Ghi giải trình", ...D("nc-service-cost")]],
	"tc.gia.tc": [["Xác nhận, loại, mở lại giá; trích bảng giá PDF", "", "@/nc-benchmark-price"]],
	"tv.gtc": [["Xác nhận, loại, mở lại giá", "", "@/nc-benchmark-price"]],
	"tc.gia.ss": [["Gợi ý, chọn, kịch bản", "", "@/price-compare"]],
	"tc.gia.pa": [["Ghi kết quả cơ quan thẩm quyền, xuất so sánh", ...D("nc-price-proposal")]],
	"nl.mh": [["Thêm, sửa mặt hàng; xác minh đơn giá", "", "@/nc-item"]],
	"nl.tb": [["Thêm, sửa thiết bị, phòng", "", "@/nc-equipment"]],
	"nl.hs": [["Thêm hồ sơ tuân thủ, kiểm ngay", "", "@/nc-equipment-compliance"]],
	"vb.tv": [["Thêm văn bản, khai báo thay thế, lập chỉ mục lại", "", "@/nc-legal-document"]],
	"vb.dm": [["Gán khoa cho dịch vụ", "", "@/nc-technical-service"]],
	"vb.ax": [["Xác nhận ánh xạ", "", "@/nc-legal-document"]],
	"qt.nd": [["Gán khoa cho người dùng, tạo người dùng", "", "@/user"]],
	"qt.mau": [["Sửa mẫu định mức", "", "@/nc-norm-template"]],
	"qt.ai": [["Thử kết nối AI, phiên bản mẫu lệnh mới", "", "@/nc-prompt-template"]],
	"qt.ts": [["Sửa tham số vận hành", "", "@/nc-settings"]],
	"qt.vt": [["Ma trận quyền", "", "@/permission-manager"]],
	"tc.tg.dn": [["Thử giả định", "", "@/sensitivity"]],
};
// "@" đầu đường dẫn được thay bằng gốc địa chỉ Desk lấy từ boot (/app hoặc /desk, AMD-NORM115-02 mục 3).
export const deskLinks = (screen, arg) =>
	(DESK[screen] || []).map(([label, withArg, plain, suffix]) => [
		label,
		(arg && withArg ? withArg.replace("{arg}", encodeURIComponent(arg)) : suffix ? plain + "/" + suffix : plain || withArg.replace("/{arg}", "")).replace(/^@/, deskBase()),
	]);

// Nhãn mục con của menu Tài chính kế toán (NORM-115 T8).
export const SUB_LABEL = {
  "tc.dv.ts": "Bộ tham số", "tc.dv.kt": "Số liệu kế toán", "tc.dv.sl": "Sản lượng và phân bổ", "tc.dv.cls": "Sản lượng cận lâm sàng",
  "tc.tg.thieu": "Dữ liệu còn thiếu", "tc.kh": "Khóa định mức", "tc.tg.kq": "Các lần tính giá", "tc.tg.gt": "Bảng giải trình",
  "tc.tg.dn": "Phân tích độ nhạy", "tc.tg.ss": "So hai lần tính", "tc.ds.cp": "Đối soát chi phí", "tc.ds.vc": "Đối soát vật chất",
  "tc.gia.tc": "Giá tham chiếu", "tc.gia.ss": "Bàn so sánh giá", "tc.gia.pa": "Phương án giá", "tc.gia.xh": "Xuất hồ sơ",
};
