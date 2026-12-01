# NORM-98 — Nhật ký hiện thực

| Task | Lệnh | Kết quả |
| :-- | :-- | :-- |
| T01 | `with_bench.sh 'migrate && run-tests --module normcore.core.test_locale_vn'` | 6 test OK (Frappe 15.127.1) |
| T02 | `with_bench.sh 'migrate && execute frappe.db.get_default --args ["number_format"]'` | in `#.###,##`; test_locale_vn 6 OK |
| T03 | `pytest normcore/tests/unit/test_norm98_format_ui.py`; `with_bench.sh 'bench build --app normcore'` | 4 passed; build không lỗi. Đối chiếu `frappe/public/js/frappe/form/formatters.js` (Frappe 15.127.1): `Currency(value, docfield, options, doc)`, dùng `docfield.precision` nếu có → bộ bọc truyền `precision` theo Currency |
| T04 | `pytest test_norm98_format_ui.py test_sensitivity_ui.py test_norm94_price_compare_ui.py test_feat_026_ui.py`; `bench build --app normcore` | 30 passed; build không lỗi. Quét `toLocaleString` ở T04 chỉ tính `.vue`, mở rộng sang `.js` ở T05 |
| T05 | `grep -rn toLocaleString normcore --include=*.js --include=*.vue \| grep -v node_modules \| grep -v /dist/`; `pytest normcore/tests/unit` | grep rỗng; 1277 passed |
| T06 | `pytest test_norm98_export_money.py test_exports_annex.py test_exports_price_comparison.py test_norm98_format_ui.py` | Trước khi sửa: 2 test đỏ (`#,##0.00`). Sau: 32 passed |
| T07 | As-Built `docs/as-built/NORM-98.md` | Đủ: cấu hình, tệp, lý do giữ độ chính xác, việc vận hành, phiên bản Frappe 15.127.1 |
| T08 (một phần) | `golden_engine.py`, `golden_cls.py`, `build_rtm.py docs`; `pytest normcore/tests/unit normcore/tests/golden --cov=...`; `check_conventions.py`; `ruff check`, `ruff format --check` | golden exit 0; `VAN DE: 0`; pytest 1333 passed, độ phủ 98%; conventions 0 lỗi; ruff xanh. **Bench đầy đủ chưa xác nhận**: `run-tests --app normcore` trên bench dùng chung ra 11 failures, 371 errors, đều là trùng khóa dữ liệu dựng test (`DG-GANG`, `QT-DV-TEST-A-KHOA-TEST-v1`) và dữ liệu `NC Job Title` BS/DD, `NC Costing Parameter Set PS-2026-03` bị commit sót cùng một giây (17:53:54) sau `test_export`; không lỗi nào liên quan định dạng số/ngày. Chưa tái hiện trên `develop` sạch; chờ CI (site mới) làm chuẩn |
| Sửa CI | `with_bench.sh run-tests --module normcore.core.test_locale_vn` | CI site mới đỏ ở `after_install`: System Settings thiếu language, time_zone (MandatoryError). Thêm `ignore_mandatory` + test `test_NORM98_apply_site_moi_chua_co_ngon_ngu`; 7 test OK |
