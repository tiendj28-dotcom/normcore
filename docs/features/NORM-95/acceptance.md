# NORM-95 — Nghiệm thu (QA Multica, Tester iu)

Commit đã kiểm: `9e56eadd49d144b606efbc9e41d6c069116658ee` (PR #98). Chỉ thêm hồ sơ, không đổi mã/test.

| Tiêu chí | Bằng chứng | Kết quả |
| :-- | :-- | :-- |
| PDF Đã ban hành và Nháp không còn `{%`, `{{` | `test_NORM95_letterhead_jinja_khong_lo_ma` kiểm cả HTML và văn bản PDF (pypdf) cả hai trạng thái; chạy trên site sạch | Đạt |
| Header đúng tên cơ sở/logo | `test_NORM95_header_tu_nc_settings` (tên, logo data URI, bỏ Letter Head mặc định, PDF chứa tên) | Đạt |
| Letter Head render được thì giữ | `test_NORM95_letterhead_render_duoc` | Đạt |
| PDF có số hiệu, phiên bản, số quyết định, ngày hiệu lực, bước | `test_NORM95_pdf_du_noi_dung_nhu_docx` | Đạt |
| `download_pdf` trả `%PDF` | các test trên | Đạt |
| Không phát sinh Error Log | `test_NORM95_khong_ghi_error_log` (Letter Head Jinja ERPNext và logo thiếu) | Đạt |
| Unit `printing` / NC Settings | 6 test `test_procedure_printing_header` đạt | Đạt |
| Toàn bộ test trên site sạch `normcore-verify.test` | `bench run-tests --app normcore`: Ran 2286 tests, OK (889s); site đã drop | Đạt |
| golden_engine.py, golden_cls.py | chạy, không lỗi | Đạt |
| Diff test | chỉ thêm test, không xóa/skip/nới (git diff origin/develop...HEAD) | Đạt |
| Phạm vi, tài liệu chỉ đọc | 13 tệp đúng TD 2.1; không chạm srs/test-cases/use-cases/golden/CLAUDE.md/.claude/.autopilot/.github | Đạt |
| CI PR #98 | 2 job pass | Đạt |

## Giới hạn
- Máy QA không có pytest nên unit chạy bằng unittest và độ phủ pytest-cov dựa vào CI xanh (không có công thức giá bị đổi).
- Chưa kiểm bằng trình duyệt (Playwright) vai không quyền/NC Auditor: không có tài khoản test; `_check_print` được các test TestPrint hiện có phủ quyền.
- wkhtmltopdf patched qt trên staging là việc vận hành (TD 2.2), không kiểm ở đây.
