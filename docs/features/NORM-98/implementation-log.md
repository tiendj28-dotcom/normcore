# NORM-98 — Nhật ký hiện thực

| Task | Lệnh | Kết quả |
| :-- | :-- | :-- |
| T01 | `with_bench.sh 'migrate && run-tests --module normcore.core.test_locale_vn'` | 6 test OK (Frappe 15.127.1) |
| T02 | `with_bench.sh 'migrate && execute frappe.db.get_default --args ["number_format"]'` | in `#.###,##`; test_locale_vn 6 OK |
