// Dữ liệu tĩnh của /nc: bản đồ nghiệp vụ (NORM-114, TD 2.4 mục 6). Không có số tiền.
export const BANDO = [
  ['Văn bản và quy trình', [['002', 'Danh sách văn bản', 'vb.tv'], ['003', 'Văn bản và mục, khai báo thay thế', 'vb.tv'], ['004', 'Ánh xạ hướng dẫn', 'vb.ax'], ['005', 'Danh sách dịch vụ', 'bs.viec'], ['006', 'Dịch vụ kỹ thuật', 'vb.dm'], ['007', 'Danh sách quy trình', 'bs.ds'], ['008', 'Yêu cầu soạn dự thảo', 'bs.moi'], ['009', 'Trình soạn quy trình', 'bs.soan'], ['010', 'Thẩm định, duyệt, ban hành', 'hd.td'], ['011', 'So sánh phiên bản', 'tk.ss'], ['012', 'Hàng đợi rà soát', 'tk.rs']]],
  ['Định mức', [['013', 'Bộ định mức', 'bs.dm'], ['014', 'Lưới định mức, xác nhận và khóa', 'tc.kh'], ['015', 'Phiếu bấm giờ', 'dd.phieu'], ['016', 'Kết quả bấm giờ', 'dd.kq']]],
  ['Giá thành', [['017', 'Mặt hàng và đơn giá', 'nl.mh'], ['018', 'Thiết bị và phòng', 'nl.tb'], ['019', 'Bộ tham số', 'tc.dv.ts'], ['020', 'Nhập số liệu kế toán', 'tc.dv.kt'], ['021', 'Sản lượng và phân bổ', 'tc.dv.sl'], ['022', 'Lần tính giá', 'tc.tg.kq'], ['023', 'Bảng giải trình dịch vụ', 'tc.tg.gt'], ['024', 'Bảng đối soát', 'tc.ds.cp']]],
  ['So sánh và phương án giá', [['025', 'Giá tham chiếu', 'tc.gia.tc'], ['026', 'Bàn so sánh giá', 'tc.gia.ss'], ['027', 'Phương án giá', 'tc.gia.pa'], ['028', 'Xuất hồ sơ', 'tc.gia.xh']]],
  ['Cận lâm sàng', [['032', 'Hệ thống xét nghiệm', 'xn.ht'], ['033', 'Kế hoạch chất lượng', 'xn.cl'], ['034', 'Chương trình ngoại kiểm', 'xn.nk'], ['035', 'Hồ sơ tuân thủ thiết bị', 'nl.hs'], ['036', 'Báo cáo hạn hồ sơ', 'nl.hs'], ['037', 'Sản lượng cận lâm sàng, xuất kho', 'tc.dv.cls'], ['038', 'Đối soát vật chất và sản lượng', 'tc.ds.vc'], ['039', 'Báo cáo thiếu dữ liệu', 'tc.tg.thieu'], ['040', 'Phân tích độ nhạy', 'tc.tg.dn'], ['041', 'Mẫu định mức', 'qt.mau']]],
  ['Trang chủ và quản trị', [['001', 'Trang chủ, việc cần làm', 'tc.nay'], ['029', 'Cấu hình AI và mẫu lệnh', 'qt.ai'], ['030', 'Nhật ký', 'ks.nk'], ['031', 'Khoa, người dùng, tham số', 'qt.nd'], ['', 'Danh mục dùng chung', 'qt.dm'], ['', 'Nhập dữ liệu từ Excel', 'qt.xl'], ['', 'Vai trò và quyền', 'qt.vt'], ['', 'Định mức một kết quả xét nghiệm', 'xn.dm'], ['', 'So hai lần tính giá', 'tc.tg.ss'], ['', 'Thu hồi quy trình', 'gd.ds'], ['', 'Tổng quan toàn viện', 'gd.tq']]]
];

// Nhãn mục con của menu Tài chính kế toán (NORM-115 T8).
export const SUB_LABEL = {
  "tc.dv.ts": "Bộ tham số", "tc.dv.kt": "Số liệu kế toán", "tc.dv.sl": "Sản lượng và phân bổ", "tc.dv.cls": "Sản lượng cận lâm sàng", "tc.xl": "Nhập từ Excel",
  "tc.tg.thieu": "Dữ liệu còn thiếu", "tc.kh": "Khóa định mức", "tc.tg.kq": "Các lần tính giá", "tc.tg.gt": "Bảng giải trình",
  "tc.tg.dn": "Phân tích độ nhạy", "tc.tg.ss": "So hai lần tính", "tc.ds.cp": "Đối soát chi phí", "tc.ds.vc": "Đối soát vật chất",
  "tc.gia.tc": "Giá tham chiếu", "tc.gia.ss": "Bàn so sánh giá", "tc.gia.pa": "Phương án giá", "tc.gia.xh": "Xuất hồ sơ",
};
