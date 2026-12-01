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
| T09 | `golden_engine.py`, `golden_cls.py`, `build_rtm.py docs`, `pytest normcore/tests/unit normcore/tests/golden --cov=...`, `check_conventions.py`; CI PR #108 | Golden ok; VAN DE: 0; 1325 passed, độ phủ 98%; conventions 0 lỗi. CI run 46676634129 ở commit 9921586: job "Tài liệu, golden, unit test" và "Test trên site Frappe v15" (toàn bộ `run-tests --app normcore` trên site mới) đều pass. Chạy bench cục bộ toàn bộ không sạch do `api/test_export.py` commit dữ liệu trên site dùng chung, nên bằng chứng bench toàn bộ lấy từ CI |
| Sửa theo Reviewer | `run-tests --module normcore.core.test_email_setup`, `--module normcore.core.test_notify` | (1) `ensure_outgoing_account` dùng savepoint, chỉ hoàn tác phần Email Account; test mới `test_NORM100_loi_luu_khong_rollback_giao_dich_cua_migrate`. (2) test TC-NOTI-01 chỉ patch `find_default_outgoing` để `frappe.throw` thật chạy; bỏ dòng cắt `message_log` ở `notify.py` thì test đỏ (đã thử), khôi phục thì xanh. (3) T09 đánh dấu. (4) ASM-NORM100-08 đủ 6 cột |
| Sửa lần 2 theo Reviewer | `run-tests --module normcore.core.test_email_setup`, `--module normcore.core.test_notify` | Test savepoint đọc giá trị NC Settings hiện có rồi gán `cur + 13`. Thử đột biến: đổi `rollback(save_point=sp)` thành `rollback()` thì `test_NORM100_loi_luu_khong_rollback_giao_dich_cua_migrate` đỏ; khôi phục mã thì 5 test xanh. `test_notify` assert `frappe.local.message_log == []`: 11 test xanh |
