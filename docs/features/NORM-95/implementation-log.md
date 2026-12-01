# NORM-95 — Nhật ký hiện thực

| Task | Lệnh | Kết quả | sha |
| :-- | :-- | :-- | :-- |
| T01 | `pytest normcore/tests/unit` (env bench) | 1274 passed, test mới 10 passed | (commit T01) |
| T02 | with_bench migrate + test_nc_settings; check_conventions | 11 tests OK; conventions rc=0 | (commit T02) |
| T03 | with_bench ... --module normcore.api.test_procedure_print (trước khi sửa mã) | ĐỎ như dự kiến: letterhead_jinja_khong_lo_ma, letterhead_render_duoc, header_tu_nc_settings (HTML còn `{%`/`{{`, không có tên đơn vị); test pdf_du_noi_dung sửa chuẩn hóa khoảng trắng tab của pdf text | (commit T03) |
| T04+T05 | with_bench migrate + --module normcore.api.test_procedure_print | 11 tests OK (gồm TestYC04PdfNhungAnh, TC-PROC-07, 5 test NORM95). Ghi chú: gộp T04 và T05 một commit; test error_log không đỏ riêng trước khi sửa. Letter Head nguồn Image: Frappe sinh HTML vào `content`, nên dùng chung đường render | (commit T04-T05) |
| T06 | `wkhtmltopdf -V` bench dev | `wkhtmltopdf 0.12.6` (dòng phiên bản không ghi "with patched qt"); đã viết docs/as-built/NORM-95.md kèm việc vận hành | (commit T06) |
| T07 | golden_engine+golden_cls; build_rtm; pytest unit+golden --cov; with_bench migrate + run-tests --app normcore; check_conventions | golden ok; RTM Must chưa có TC: 0; 1329 passed, cov 98%; bench 2280 tests OK; conventions rc=0 | (commit T07) |
| CI | ruff format --check (0.17.6) | sửa định dạng `_header`, 636 tệp đạt | (commit sửa CI) |
| CI | log CI: ModuleNotFoundError pytest khi `run-tests --app` import test unit | viết lại test_procedure_printing_header.py bằng unittest (6 test OK), format ruff đạt | (commit sửa CI 2) |
