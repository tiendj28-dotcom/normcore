# NORM-101 — Thiết kế giao diện

Không có màn hình mới hay đổi giao diện. Bản sửa chỉ đổi cờ `read` của Notification Log (chuông thông báo chuẩn của Desk) và thêm patch dữ liệu.

Hành vi người dùng thấy (kiểm tay ở tiêu chí 7 của `technical-design.md`):

- Chuông thông báo (thanh điều hướng Desk): sau khi chứng từ qua bước, thông báo "{tên}: chờ …" của bước đó hiện là đã đọc (không còn tô đậm, không tính vào số chưa đọc). Thông báo kết quả ("đã ban hành", "đã duyệt", "bị từ chối …") vẫn chưa đọc cho người lập.
- Bấm một thông báo mở form của đúng chứng từ (`/app/nc-clinical-procedure/<tên>` hoặc `/app/nc-price-proposal/<tên>`); route tương đối, không phụ thuộc `host_name`.
- Trang chủ Normcore (việc chờ, FR-NOTI-003): không đổi; nguồn việc chờ đọc trạng thái chứng từ, không đọc Notification Log.

Không có chuỗi giao diện mới, không cần bản dịch.
