# NORM-100 — Nhật ký hiện thực

Frappe bench dev: 15.127.1. Mọi lệnh bench qua `scripts/with_bench.sh`.

| Task | Lệnh | Kết quả |
| :-- | :-- | :-- |
| T01 | `pytest normcore/tests/unit/test_email_setup.py` | Đỏ (chưa có module), sau khi thêm `email_setup.py`: 7 passed |
| T02 | `run-tests --module normcore.core.test_email_setup` | tạo/cập nhật/không đổi, giữ tài khoản khác, lỗi lưu không ném ra: xanh. Lưu ý `smtp_port` là Data (chuỗi) nên so sánh bằng chuỗi |
| T03 | như T02 | `status()` đủ khóa, không có mật khẩu: 4 test xanh. Bổ sung: `host_name.ok` đòi `get_url()` trùng `host_name` (Frappe tự nối `:8000` khi thiếu `restart_supervisor_on_update`) |
| T04 | `run-tests --module normcore.core.test_notify` | 11 test xanh (gồm test mới). Lệch TD 3.2: không kiểm `find_outgoing` trước khi gửi, xem ASM-NORM100-08 |
| T05 | `run-tests --module normcore.api.test_notify_email_steps` | Quy trình: Gửi duyệt→trưởng khoa; Đồng ý→NC Council Member; Thông qua→NC Director; Ban hành→người soạn; Từ chối→người soạn; liên kết `https://normcore.example.vn/app/nc-clinical-procedure/<tên>`; không Email Queue lỗi. Test dùng `sendmail` xếp hàng (now=False) và chặn `db.commit`: in_test của Frappe gửi ngay và commit dữ liệu test |
| T06 | như T05; `run-tests --module normcore.api.test_price_proposal` | Phương án giá 2 khoa: 4 test xanh; test_price_proposal 34 xanh |
| T07 | `git grep -n "mail_password" -- normcore docs` | Chỉ tên khóa và giá trị giả `gia-lap*` trong test; không có mật khẩu thật, không có site_config.json |
| T08 | — | `docs/as-built/NORM-100.md` |
