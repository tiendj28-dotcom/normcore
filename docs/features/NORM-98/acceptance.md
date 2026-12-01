# NORM-98 — Nghiệm thu (QA Multica, Tester iu)

Commit đã kiểm: `a848fc8d4780cec5ccc8fbcef46ec9782ab990a1` (PR #102). Chỉ thêm hồ sơ, không đổi mã/test.

| Tiêu chí | Bằng chứng | Kết quả |
| :-- | :-- | :-- |
| System Settings `number_format=#.###,##`, date `dd/mm/yyyy` đặt bằng mã (CF-006: theo SRS NFR-LOC-001) | Site sạch `normcore-verify.test` sau install: `number_format="#.###,##"`, `date_format="dd/mm/yyyy"` | Đạt |
| Currency VND không phần lẻ, ký hiệu "đ" bên phải | `test_locale_vn`, `test_norm98_format_ui` (đạt trong run-tests) | Đạt |
| Trang độ nhạy, so sánh giá không còn HTML, tiền kiểu Việt | `test_norm98_format_ui` (kiểm nguồn Vue/JS, nc_format.js) | Đạt (mức test tĩnh) |
| Phụ lục Excel/PDF cùng định dạng | `test_norm98_export_money` (gồm ghi chú lệch/chênh kiểu Việt) | Đạt |
| Golden không đổi, độ chính xác lưu 2 | golden_engine.py, golden_cls.py exit 0; `test_NORM98_do_chinh_xac_luu_giu_2` | Đạt |
| Toàn bộ test trên site sạch | `bench run-tests --app normcore`: Ran 2315 tests, OK (825s); site đã drop | Đạt |
| Unit + golden + độ phủ | 1336 passed, độ phủ 98% | Đạt |
| build_rtm, check_conventions | không lỗi mới | Đạt |
| Diff test | chỉ thêm tệp test mới, không xóa/skip/nới | Đạt |
| Phạm vi, tài liệu chỉ đọc | không chạm srs/test-cases/use-cases/golden/CLAUDE.md/.claude/.autopilot/.github | Đạt |
| CI PR #102 | 2 job pass | Đạt |

## Giới hạn
- Chưa kiểm bằng trình duyệt (Playwright): site http://112.213.88.40:8100 là staging chưa chứa mã của PR này, và không có tài khoản test vai Auditor/không quyền. Các tiêu chí giao diện (độ nhạy, bàn so sánh giá, form/danh sách, nút giá hiệu chỉnh CPI) chỉ được phủ bằng test tĩnh; cần người xem lại sau khi lên staging.
- Lệch 1 đồng giữa tổng hiển thị và tổng lưu là hành vi đã ghi trong As-Built.
