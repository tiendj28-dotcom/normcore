# As-Built NORM-99 — Đặt ngôn ngữ hệ thống tiếng Việt (H-04)

Issue NORM-99. Thiết kế: `docs/features/NORM-99/technical-design.md`; nhật ký: `docs/features/NORM-99/implementation-log.md`; giả định: `docs/decisions/assumptions/NORM-99.md`. NFR: NFR-USE-001. Frappe bench dev: 15.127.1; site nghiệm thu chạy v16 (DEF-NORM94-01). Không đổi DocType, quyền, công thức, golden.

## Tệp đã thêm (theo TD)
- 2.1 `normcore/core/site_locale.py::ensure_site_language`: bật Language `vi`; đặt `System Settings.language = vi` và `defaults.lang = vi`; `app_name` ("Frappe" mặc định hoặc trống) của System Settings và Website Settings thành "Normcore" (tên khác thì giữ); xóa cache. Chạy lại không đổi thêm.
- 2.2 `normcore/patches/set_system_language_vi.py` (khai báo trong mục `[post_model_sync]` của `patches.txt`, sau `backfill_reconciliation_type` và trước các patch của NORM-102, `clear_replaced_needs_update`, `set_vn_locale`, `close_stale_notifications`; thứ tự này không ảnh hưởng vì các patch kia không ghi `language`; chạy một lần); `after_install` qua `normcore/hook_registry/NORM-99.json`.
- 2.3 `site_locale.guest_language` (`before_request`): khách không có `_lang`, không có cookie `preferred_language` hợp lệ thì dùng ngôn ngữ hệ thống thay vì `Accept-Language`. Người đã đăng nhập không đổi.
- 2.4 `normcore/translations/vi.d/NORM-99.csv`: 35 chuỗi Frappe v16 chưa có bản dịch. Thêm `vi.d/NORM-99-js.csv`: 9 chuỗi trang đăng nhập đã có trong Frappe 15.127.1 nhưng thiếu trên Frappe v15 mới nhất của CI (ASM-NORM99-07).
- 2.5 Email hệ thống: không cần mã; nhờ 2.3 thư đặt lại mật khẩu của khách có tiêu đề "Đặt lại mật khẩu".
- 2.6 `site_locale.translate_login_title` (`update_website_context`): tiêu đề tab trang đăng nhập/đặt mật khẩu.
- Sổ hook (`core/hook_registry.py`, `hooks.py`): thêm khóa `before_request`, `update_website_context`.

## Cách kiểm
- `scripts/with_bench.sh 'bench --site normcore.test migrate && bench --site normcore.test run-tests --app normcore --module normcore.core.test_site_locale'` (12 test).
- `pytest normcore/tests/unit/test_hook_registry.py normcore/tests/unit/test_norm99_login_vi.py`.

## Lệch nhỏ so với thiết kế
- Site Frappe cài sẵn `app_name = "Frappe"` ở cả hai nơi (không để trống) nên "Frappe" cũng được coi là chưa đặt, xét từng nơi System Settings và Website Settings riêng (ASM-NORM99-06); nếu không trang đăng nhập vẫn ghi "Đăng nhập vào Frappe".
- Test 6 bỏ qua dòng ghi công chân trang "Được xây dựng trên Frappe" (tên khung phần mềm, không phải nhãn).
- Test 7 chỉ kiểm tiêu đề thư: Frappe che nội dung thư đặt lại mật khẩu ("REDACTED") trong Email Queue.
- Test 9: login.js dùng Jinja `_()`, không phải `__()`; test quét `_()`.
- Test 6, 9 chạy trên giao diện v15; phần v16 được bảo vệ bằng test 8 (bản dịch).

## Việc của người vận hành
1. Sau khi deploy: `bench --site <site nghiệm thu> migrate` (patch đặt ngôn ngữ chạy một lần).
2. Mở `/login` bằng trình duyệt tiếng Anh, chưa đăng nhập, kiểm bằng mắt theo `ui-design.md` mục 3 (site v16, chưa kiểm được ở bench dev).
3. Người dùng đã có `User.language = en` vẫn thấy tiếng Anh sau đăng nhập (ASM-NORM99-04). Đổi hàng loạt nếu muốn: `bench --site <site> execute frappe.db.sql --args '["update tabUser set language=\"vi\" where language=\"en\""]'` rồi `bench --site <site> clear-cache`.
