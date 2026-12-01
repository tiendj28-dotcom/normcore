# NORM-99 — Thiết kế giao diện (ngôn ngữ hệ thống tiếng Việt, H-04)

Không có màn hình mới, không đổi bố cục. Các trang dưới đây là trang chuẩn của Frappe dành cho khách (chưa đăng nhập) và email hệ thống; normcore chỉ đổi **ngôn ngữ hiển thị** (technical-design mục 2). Không ghi đè template của Frappe. Nhãn theo NFR-USE-001.

## 1. Trang và trạng thái phải hiển thị tiếng Việt

Khách mở trang với trình duyệt bất kỳ (kể cả `Accept-Language: en-US`), chưa tự chọn ngôn ngữ.

| Trang | Đường dẫn | Phần tử (v15 / v16) | Hiển thị mong đợi |
| :-- | :-- | :-- | :-- |
| Đăng nhập | `/login` | Tiêu đề tab | Đăng nhập |
| | | Tiêu đề thẻ | v15: "Đăng nhập vào Normcore"; v16: "Xin chào! Vui lòng đăng nhập để tiếp tục." |
| | | Ô email, ô mật khẩu (placeholder/nhãn ẩn) | Email / Mật khẩu |
| | | Nút chính | v15: "Đăng nhập"; v16: "Tiếp tục" / "Đăng nhập" |
| | | Liên kết | Quên mật khẩu?; Đăng nhập bằng liên kết email; Đăng nhập bằng mật khẩu (v16) |
| | | Hiện/ẩn mật khẩu | Hiển thị / Ẩn |
| | | Lỗi sai mật khẩu | v15: "Đăng nhập không hợp lệ. Thử lại."; v16: "Thông tin đăng nhập không đúng, vui lòng thử lại." |
| Quên mật khẩu | `/login#forgot` | Tiêu đề, hướng dẫn, nút | Quên mật khẩu; "Nhập email của bạn, hệ thống sẽ gửi liên kết đặt lại mật khẩu" (v16); Đặt lại mật khẩu / Gửi liên kết |
| | | Thành công | v15: "Hướng dẫn đã được gửi email"; v16: "Đã gửi liên kết đặt lại mật khẩu qua email", "Vui lòng kiểm tra email.", "Chưa nhận được liên kết?", "Gửi lại" |
| | | Quay lại | Quay lại Đăng nhập (v15) / Quay lại đăng nhập (v16) |
| Đăng nhập bằng liên kết email | `/login#login-with-email-link` | Nút, thông báo | Gửi liên kết đăng nhập; "Liên kết đăng nhập đã được gửi đến email của bạn" |
| Đặt mật khẩu mới | `/update-password?key=…` | Tiêu đề, ô, thước độ mạnh | Đặt lại mật khẩu; Mật khẩu mới; "Độ mạnh:" Yếu / Tốt …; "Tối thiểu 8 ký tự, có ít nhất một chữ số hoặc ký tự đặc biệt." (v16) |
| | | Mật khẩu hết hạn | "Mật khẩu đã hết hạn. Vui lòng đặt mật khẩu mới." |

Chữ "Frappe" hoặc "sinh tố" không xuất hiện ở bất kỳ trang nào trên (tên ứng dụng là "Normcore" khi site chưa đặt tên riêng, ASM-NORM99-03).

## 2. Email hệ thống

| Email | Tiêu đề | Nội dung chính |
| :-- | :-- | :-- |
| Đặt lại mật khẩu | Đặt lại mật khẩu | "Bấm nút dưới đây để đặt lại mật khẩu.", nút "Đặt lại mật khẩu", "Liên kết hết hạn sau {n} phút.", "Hoặc sao chép và dán:" |
| Liên kết đăng nhập | Đăng nhập vào Normcore | "Bấm nút dưới đây để đăng nhập.", "Nếu bạn không yêu cầu, hãy bỏ qua email này. Tài khoản của bạn vẫn an toàn." |
| Người dùng mới | Chào mừng đến với {site} / Hoàn thành đăng ký | "Chào {tên}, tài khoản của bạn đã được tạo tại {site}…", nút "Hoàn tất đăng ký" |

## 3. Kiểm bằng mắt (người vận hành, sau deploy lên site nghiệm thu v16)

1. Cửa sổ ẩn danh, trình duyệt tiếng Anh, mở `/login`: không còn "Password", "Continue", "Sign In", "Forgot password?"; tab "Đăng nhập".
2. Bấm "Quên mật khẩu?", nhập email tài khoản thử, gửi: thông báo tiếng Việt; email nhận được tiếng Việt.
3. Bộ chọn ngôn ngữ ở chân trang (nếu bật) chọn English → trang chuyển tiếng Anh (quyền tự chọn còn nguyên); xóa cookie → lại tiếng Việt.

Không có thay đổi Desk, trang Vue hay form nghiệp vụ; 1366 × 768 và bàn phím giữ như Frappe.
