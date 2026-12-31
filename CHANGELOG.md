# Nhật ký thay đổi

Định dạng theo Keep a Changelog, viết bằng tiếng Việt.

## Quy ước phiên bản

- SemVer `MAJOR.MINOR.PATCH`; nguồn duy nhất là `normcore/__init__.py::__version__` (Frappe đọc qua `get_versions()`).
- Mỗi đợt đưa lên `main` (một đợt = nhóm sửa lỗi/tính năng sau một lần nghiệm thu) tăng MINOR, PATCH về 0. Sửa nóng giữa hai đợt tăng PATCH.
- R1, R2, R3 lần lượt là `1.0.0`, `2.0.0`, `3.0.0` (khớp tag ở CLAUDE.md mục 9).
- PR cuối của đợt đổi `__version__` và thêm mục dưới đây trên develop; người merge gắn tag `v<phiên bản>` khi vào `main`.
- Mục đầu tiên (mới nhất) phải trùng `__version__` (có test kiểm).

## [Chưa phát hành]

- NORM-117: Phiếu cập nhật v1, đợt 3 và 4. Tiền ăn phiên trực luôn theo mức nhà nước (đổi giá của lần tính có khai tiền ăn riêng); Phụ lục II đến V in tên khoa, loại giá, quy tắc thay cho mã, Phụ lục II ghi phần ngân sách nhà nước đã trừ; form lần tính hiện số đề xuất trước khi lưu; bộ mức nhà nước liên kết văn bản trong thư viện; mỗi loại bản ghi một bộ đếm mã; sửa câu báo, nhãn và cảnh báo ở các màn soạn quy trình, định mức, giải trình, chuông thông báo. Thêm lệnh máy chủ liệt kê và dọn dữ liệu thử, mặc định chỉ liệt kê.
- NORM-116: Phiếu cập nhật v1, đợt 1 và 2. Chặn gửi và duyệt quy trình còn "[Cần điền]"; mỗi lần chuyển trạng thái có thông báo mới, bấm vào mở đúng màn; việc rà soát và ô Khoa chỉ theo khoa được gán; nguồn soạn quy trình chỉ lấy văn bản hướng dẫn, không có thì chỉ tạo khung trống; tạo phiên bản định mức mới không bị bản nháp cũ chặn; tách Điều không nhầm câu dẫn chiếu; nạp thử Excel báo đủ lỗi như khi ghi.
- NORM-115: Sửa 7 lỗi thấy khi chạy trên site chính: tỷ lệ ngân sách 0% bị đổi thành số đề xuất khi tạo lần tính, thứ tự tìm mục hướng dẫn, liên kết văn bản ở màn Rà soát quy trình, mã kỹ thuật còn sót, thông báo chặn duyệt khó đọc.
- FEAT-040: Phụ cấp phẫu thuật, thủ thuật và phụ cấp trực theo Nghị định 192/2026/NĐ-CP vào giá thành theo bốn nhóm tự chủ. Thêm bộ mức phụ cấp, dòng Phụ cấp theo ca trong định mức, hai cột ở tệp số kế toán, đối soát, hai dòng ở Phụ lục II và hai cột ở Phụ lục III.

## [0.1.0] - 2026-12-04

Đợt sửa lỗi sau nghiệm thu 1–5.

- NORM-94: Sửa tính lỗ/lãi đúng tiêu chí nghiệm thu.
- NORM-95: PDF quy trình kỹ thuật không còn lộ mã Jinja của letterhead (YC-04).
- NORM-96: Kiểm luồng xác nhận khoa của phương án giá bằng tài khoản trưởng khoa.
- NORM-97: So sánh giá xử lý tháng tính giá chưa có CPI (YC-06).
- NORM-98: Định dạng số, ngày theo Việt Nam (YC-05, H-05).
- NORM-99: Đặt ngôn ngữ hệ thống tiếng Việt (H-04).
- NORM-100: Cấu hình email gửi đi mặc định (H-03).
- NORM-101: Thông báo cũ không tự đánh dấu đã đọc (YC-10).
- NORM-102: `get_export_options` không trả `bundle = null` sau khi tạo lại tệp nén (YC-08).
- NORM-103: Làm rõ việc xóa cờ "Cần cập nhật" của bộ định mức cũ (YC-01).
- NORM-104: Đổi Thư ký Hội đồng trong NC Settings (H-06).
- NORM-105: Kiểm các phần chưa test được (YC-07, H-07).
- NORM-106: Điều phối tạo FEAT kế tiếp theo build-order.
- NORM-107: Bàn so sánh giá không còn báo "Không mở được" (NEW-01).
- NORM-108: Chạy CI trên Frappe v16 và cập nhật tài liệu nền tảng (H-02, YC-01).
- NORM-109: Cấu hình email gửi đi trên staging, kiểm email từng bước duyệt (H-03).
- NORM-110: Đặt Thư ký Hội đồng thật trên site nghiệm thu (H-06).
- NORM-111: Kiểm đầu-cuối YC-02, trưởng khoa xác nhận phương án giá liên khoa.
- NORM-112: Kiểm đầu-cuối YC-07 (xác nhận dưới giá thành qua API) và YC-03 (`create_revision`).
- NORM-113: Tăng phiên bản app lên 0.1.0; PDF/DOCX quy trình định dạng số theo cài đặt hệ thống (`5` thay vì `5.0`).
