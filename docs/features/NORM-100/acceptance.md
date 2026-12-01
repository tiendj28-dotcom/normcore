# Nghiệm thu NORM-100 (QA, Multica)

Commit đã kiểm: `95b778fc46fa7fba5db7bb037fc654aa2878075c` (PR #108).

| Tiêu chí | Bằng chứng | Kết quả |
| :-- | :-- | :-- |
| Chạy toàn bộ trên site sạch `normcore-verify.test` (new-site, install-app, run-tests, drop-site, một lần gọi) | `Ran 2285 tests in 804s`, `OK` | Đạt |
| pytest unit + golden + độ phủ | 1325 passed, 229 subtests; độ phủ costing + benchmark 98% (≥ 90%) | Đạt |
| golden_engine.py, golden_cls.py, build_rtm.py docs | exit 0, không thêm vấn đề | Đạt |
| check_conventions.py | exit 0 | Đạt |
| CI PR #108 (`gh pr checks 108`) | Tài liệu/golden/unit: pass; Test trên site Frappe v15: pass | Đạt |
| TC-NOTI-01: mỗi bước quy trình (Gửi duyệt, Đồng ý, Thông qua, Ban hành, Từ chối) và phương án giá (Gửi duyệt, Xác nhận, Phê duyệt, Từ chối) gửi email đúng người, link `https://<tên miền>/app/<doctype>/<tên>`, không Email Queue lỗi | `api/test_notify_email_steps.py` (3 lớp test, assertion so tập người nhận, số thư, link, Email Queue lỗi = rỗng) | Đạt |
| Không còn hộp "Vui lòng cấu hình Tài khoản Email đi mặc định" khi thiếu tài khoản | `core/test_notify.py::test_TC_NOTI_01_khong_co_email_account_khong_hien_loi` (message_log rỗng, 1 Error Log, thông báo trong ứng dụng vẫn có) | Đạt |
| Email Account từ site_config, idempotent, không mật khẩu trong repo | `tests/unit/test_email_setup.py`, `core/test_email_setup.py`; rà mã `email_setup.py`: mật khẩu chỉ đọc từ `frappe.conf`, lỗi SMTP không ném ra khỏi migrate | Đạt |
| Soát diff test | Không test bị xóa, skip, nới; dòng bị bỏ duy nhất là import `notify` được thay bằng import `email_setup, notify` | Đạt |
| Phạm vi, tài liệu chỉ đọc | Chỉ chạm notify.py, email_setup.py, hook_registry, test và hồ sơ NORM-100; không đổi srs, test-cases, use-cases, golden, implementation-plan, CLAUDE.md, .claude, .autopilot, .github | Đạt |
| Vai trò không quyền / NC Auditor | Email không mở thêm quyền đọc: `status()` không trả mật khẩu; thông báo giữ nguyên người nhận cũ; bộ test quyền sẵn có đều qua trong 2285 test | Đạt |

## Giới hạn
- Chưa gửi email thật qua SMTP của chủ dự án; test dùng tài khoản giả, chỉ xếp hàng Email Queue. Nghiệm thu thật do người vận hành làm sau khi cấu hình `site_config` (As-Built).
- Giao diện chưa kiểm bằng trình duyệt: staging chạy bản develop, chưa có mã PR này. `status()` trên site sạch báo `ok: false` đúng như kỳ vọng (chưa cấu hình SMTP/host_name/scheduler).
