# NORM-105 — Thiết kế giao diện

Không có màn hình mới hay đổi giao diện. Kiểm trên màn hình sẵn có (runbook `technical-design.md` mục 4):

- SCR-DSK-027 Phương án giá — hộp thoại "Phê duyệt" của Giám đốc (FEAT-030, NORM-94 YC-07): danh sách dòng dưới giá thành có ô chọn xác nhận; gửi `apply_action` với `acknowledged` (cùng API, ASM-NORM105-01). Thông báo lỗi giữ nguyên: tiêu đề "Chưa phê duyệt được", nội dung "Dòng {mã} · {tên dịch vụ}: giá đề xuất {x} thấp hơn giá thành toàn bộ {y}, Giám đốc cần xác nhận riêng dòng này".
- SCR-DSK-028 Hộp thoại "Xuất hồ sơ" (FEAT-019, NORM-94 H-07): NC Auditor mở và tải được mọi loại tệp mà mình đọc được bản ghi nguồn.
- Form NC Clinical Procedure: nút In PDF, Tải DOCX hiện cho NC Auditor; không có nút Hành động.
- Danh sách DocType nghiệp vụ: menu Export của Desk dùng được với NC Auditor; không có Nhập dữ liệu, Xóa, Tạo mới.
- Trạng thái chỉ đọc của NC Auditor theo FEAT-039: form không có nút Lưu.
