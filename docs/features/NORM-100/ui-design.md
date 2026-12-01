# NORM-100 — Thiết kế giao diện

Không có màn hình mới, không đổi màn hình SCR-DSK nào của normcore.

Các điểm người dùng thấy:

1. **Bấm nút duyệt khi site chưa có Email Account gửi đi** (SCR-DSK quy trình — form NC Clinical Procedure; SCR-DSK-027 Phương án giá): thao tác thành công như bình thường, **không còn** hộp "Vui lòng cấu hình Tài khoản Email đi mặc định". Thông báo chuông và trang chủ (FR-NOTI-001, FR-NOTI-003) không đổi.
2. **Email thông báo**: dùng mẫu `new_notification` của Frappe (như ASM-002-14). Tiêu đề thư = tiêu đề Notification Log tiếng Việt hiện có (ví dụ "QT-0001: chờ trưởng khoa duyệt", "PA-0003: chờ phê duyệt"); đầu thư dịch theo ngôn ngữ người nhận (`vi`); nút/liên kết mở `https://<tên miền>/app/<doctype>/<tên>`. Không đổi mẫu.
3. **Email Account "NormCore"**: form chuẩn Email Account của Frappe (Desk → Email Account), chỉ System Manager thấy. Trường mật khẩu hiển thị dạng ẩn như mọi trường Password. Không tùy biến form.

Kiểm 1366 × 768, bàn phím, tương phản: không áp dụng (không có giao diện mới). Thông báo máy chủ mới chỉ ghi Error Log (tiếng Việt), không hiện cho người dùng.
