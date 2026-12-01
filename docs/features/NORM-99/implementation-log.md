# NORM-99 — Nhật ký hiện thực

Bench dev: Frappe 15.127.1. Mọi lệnh bench qua `scripts/with_bench.sh`.

| Task | Lệnh | Kết quả |
| :-- | :-- | :-- |
| T01 | `~/frappe-bench/env/bin/python -m pytest normcore/tests/unit/test_hook_registry.py` | 11 passed (khóa `before_request`, `update_website_context`) |
| T02, T03 | `scripts/with_bench.sh 'bench --site normcore.test migrate; bench --site normcore.test run-tests --app normcore --module normcore.core.test_site_locale'` | Lần chạy đầu 7/8 xanh; `test_NORM99_khach_accept_language_en_dung_vi` đỏ vì Frappe trả `en-US` chứ không phải `en` (sửa lệnh khẳng định thành khác `vi`); sau đó 8 test xanh |
| T04 | `python3 scripts/build_generated.py`; `pytest normcore/tests/unit/test_norm99_login_vi.py`; đối chiếu `gh api repos/frappe/frappe/contents/frappe/locale/vi.po?ref=version-16` với `vi.d/NORM-99.csv` | 35 chuỗi; không chuỗi nào đã có bản dịch trong `vi.po` v16 (danh sách trùng rỗng); 1 passed |
| T05 | `run-tests --module normcore.core.test_site_locale` | Đỏ lần đầu: (a) trang đăng nhập còn "Frappe" vì `app_name` mặc định của site là "Frappe" chứ không trống → coi "Frappe" là chưa đặt; (b) dòng chân trang "Được xây dựng trên Frappe" bị bỏ khỏi so khớp; (c) email: site test thiếu tài khoản gửi → tạo tạm trong test, nội dung thư bị Frappe che → kiểm tiêu đề; (d) `login.js` dùng `_()`; (e) giới hạn tốc độ → IP ngẫu nhiên. Sau sửa 12 test xanh |
| T04 (bổ sung) | `run-tests --module normcore.core.test_site_locale`; CI PR #105 | CI chạy Frappe v15 mới nhất thiếu bản dịch 9 chuỗi trang đăng nhập (đã có ở 15.127.1); thêm `vi.d/NORM-99-js.csv` (ASM-NORM99-07). 12 test xanh; CI xanh ở head `451a4e5` |
