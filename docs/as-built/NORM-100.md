# As-Built NORM-100 — Email Account gửi đi mặc định và email từng bước duyệt (H-03)

Issue NORM-100. Thiết kế: `docs/features/NORM-100/technical-design.md`; nhật ký: `docs/features/NORM-100/implementation-log.md`; giả định: `docs/decisions/assumptions/NORM-100.md`. Frappe bench dev: 15.x (v16 chưa kiểm được trên bench này, ASM-NORM94-01; `EmailAccount.find_outgoing` có ở cả hai).
Không có DocType mới, không đổi data-model, không chạm công thức giá.

## Tệp và hàm
- `normcore/core/email_setup.py`: `account_spec(conf)` (thuần), `link_base_ok(host_name)` (thuần), `ensure_outgoing_account()` (đăng ký `after_migrate` ở `normcore/hook_registry/NORM-100.json`; idempotent, không bao giờ ném lỗi), `status()` (không có mật khẩu).
- `normcore/core/notify.py::_email`: lỗi gửi email không còn để lại hộp "Vui lòng cấu hình Tài khoản Email đi mặc định" cho người duyệt (cắt `message_log`), ghi một Error Log cho mỗi request. Thông báo trong ứng dụng không đổi.
- Test: `tests/unit/test_email_setup.py`, `core/test_email_setup.py`, `core/test_notify.py::test_TC_NOTI_01_khong_co_email_account_khong_hien_loi`, `api/test_notify_email_steps.py` (từng bước quy trình và phương án giá, TC-NOTI-01).

## Cấu hình cho người vận hành (không làm trong PR, mật khẩu không vào repo)
```
bench --site <site> set-config mail_server <smtp>
bench --site <site> set-config mail_port 587
bench --site <site> set-config use_tls 1
bench --site <site> set-config mail_login <tài khoản>
bench --site <site> set-config mail_password '<mật khẩu>'
bench --site <site> set-config auto_email_id <địa chỉ gửi>
bench --site <site> set-config email_sender_name "NormCore"
bench --site <site> set-config host_name https://<tên miền>
bench --site <site> set-config restart_supervisor_on_update 1   # hoặc restart_systemd_on_update 1 (xem lưu ý)
bench --site <site> migrate                    # hoặc: bench --site <site> execute normcore.core.email_setup.ensure_outgoing_account
bench --site <site> enable-scheduler
bench --site <site> execute normcore.core.email_setup.status    # mọi mục ok: true
bench --site <site> set-config mail_password ''                 # tùy chọn: Email Account vẫn giữ mật khẩu đã mã hóa
```
**Lưu ý liên kết:** `frappe.utils.get_url` tự nối `:8000` vào `host_name` khi site có `webserver_port` mà không đặt `restart_supervisor_on_update` hoặc `restart_systemd_on_update` (gặp ở bench dev). Production nên đặt một trong hai khóa này (hoặc ghi cổng vào `host_name` nếu thật sự dùng cổng). `status()` báo `host_name.ok = false` kèm `link_base` thực tế khi lệch.

## Giới hạn
- Chưa gửi email thật tới SMTP của chủ dự án; test dùng tài khoản giả và chỉ xếp hàng Email Queue. Nghiệm thu thật (TD mục 4, cuối) do người vận hành làm sau khi merge và cấu hình.
- Lệch thiết kế 3.2: không kiểm `find_outgoing()` trước khi gửi (test cũ `test_FR_NOTI_002_email_khi_co_may_chu` patch `frappe.sendmail` mà không có tài khoản, không được sửa). Kết quả như nhau: người duyệt không thấy hộp lỗi, một Error Log mỗi request; ghi ở ASM-NORM100-08.
