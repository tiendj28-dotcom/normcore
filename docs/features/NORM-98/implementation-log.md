# NORM-98 — Nhật ký hiện thực

| Task | Lệnh | Kết quả |
| :-- | :-- | :-- |
| T01 | `with_bench.sh 'migrate && run-tests --module normcore.core.test_locale_vn'` | 6 test OK (Frappe 15.127.1) |
| T02 | `with_bench.sh 'migrate && execute frappe.db.get_default --args ["number_format"]'` | in `#.###,##`; test_locale_vn 6 OK |
| T03 | `pytest normcore/tests/unit/test_norm98_format_ui.py`; `with_bench.sh 'bench build --app normcore'` | 4 passed; build không lỗi. Đối chiếu `frappe/public/js/frappe/form/formatters.js` (Frappe 15.127.1): `Currency(value, docfield, options, doc)`, dùng `docfield.precision` nếu có → bộ bọc truyền `precision` theo Currency |
