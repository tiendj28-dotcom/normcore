# NORM-95 — Nhật ký hiện thực

| Task | Lệnh | Kết quả | sha |
| :-- | :-- | :-- | :-- |
| T01 | `pytest normcore/tests/unit` (env bench) | 1274 passed, test mới 10 passed | (commit T01) |
| T02 | with_bench migrate + test_nc_settings; check_conventions | 11 tests OK; conventions rc=0 | (commit T02) |
| T03 | with_bench ... --module normcore.api.test_procedure_print (trước khi sửa mã) | ĐỎ như dự kiến: letterhead_jinja_khong_lo_ma, letterhead_render_duoc, header_tu_nc_settings (HTML còn `{%`/`{{`, không có tên đơn vị); test pdf_du_noi_dung sửa chuẩn hóa khoảng trắng tab của pdf text | (commit T03) |
