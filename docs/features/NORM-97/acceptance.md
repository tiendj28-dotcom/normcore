# NORM-97 — Nghiệm thu (QA Multica, Tester iu)

Commit đã kiểm: `8d33943c52a1123a8d646eaf72252e385776745a` (PR #104). Chỉ thêm hồ sơ, không đổi mã/test.

| Tiêu chí | Bằng chứng | Kết quả |
| :-- | :-- | :-- |
| TC-BM-04: 200.000 ở chỉ số 100, tháng tính 104 → 208.000 | `test_TC_BM_04_van_dung_cong_thuc` (unit) đạt | Đạt |
| TG-2026-018: 36.000 × 106,34 ÷ 102,26 = 37.436,34 khi có CPI | `TestNORM97Cpi` (bench, site sạch) | Đạt |
| Thiếu CPI → có cảnh báo, không im lặng; nhãn nói rõ không hiệu chỉnh | `TestNORM97Cpi`, `test_NORM97_cpi_*` | Đạt |
| Giá gốc + giá hiệu chỉnh + tháng CPI đã dùng | API `_cpi_info`/`adjustment_label`; test API | Đạt |
| Cảnh báo trong Excel xuất (FR-OUT-007) | `test_exports_price_comparison`, `test_price_proposal` | Đạt |
| UI: khối cảnh báo, liên kết nhập CPI theo quyền | `test_norm97_price_compare_ui` (tĩnh) | Đạt (tĩnh) |
| Toàn bộ test trên site sạch `normcore-verify.test` | `bench run-tests --app normcore`: Ran 2314 tests, OK (841s); site đã drop | Đạt |
| pytest unit + golden + độ phủ | 1339 passed; độ phủ 98% | Đạt |
| golden_engine, golden_cls, build_rtm (VAN DE: 0), check_conventions | chạy, không lỗi | Đạt |
| Diff test | chỉ thêm, không xóa/skip/nới | Đạt |
| Phạm vi, tài liệu chỉ đọc | 16 tệp đúng TD; không chạm srs/test-cases/use-cases/golden/CLAUDE.md/.claude/.autopilot/.github | Đạt |
| CI PR #104 | 2 job pass | Đạt |

## Giới hạn
- Chưa thao tác bằng trình duyệt (Playwright) với vai không quyền/NC Auditor: không có tài khoản test; quyền API không đổi, nút nhập CPI ẩn theo `can_create("NC CPI Index")`.
- Quy tắc ASM-NORM97-01 (giữ giá gốc + cảnh báo) do BA/Lead chốt theo BR-ADJ-009.
