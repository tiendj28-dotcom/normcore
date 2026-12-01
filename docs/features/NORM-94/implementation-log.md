# NORM-94 — Nhật ký hiện thực

Bench dev: Frappe (xem T05 cho phiên bản). Mọi lệnh bench qua `scripts/with_bench.sh`.

| Task | Lệnh | Kết quả |
| :-- | :-- | :-- |
| T01 | `scripts/with_bench.sh 'bench --site normcore.test migrate && bench --site normcore.test run-tests --app normcore --module normcore.api.test_price_proposal'` | Trước khi sửa JSON: `test_TC_PRICE_04_truong_khoa_user_permission_nhieu_khoa` đỏ (`has_permission` False với User Permission áp mọi DocType). Sau khi đặt `ignore_user_permissions` cho 5 trường: 27 test xanh |
| T02 | `run-tests --module normcore.api.test_norm` | Test mới đỏ (chưa có API), sau khi thêm `service_norm_sources`: 35 test xanh |
| T03 | `~/frappe-bench/env/bin/python -m pytest normcore/tests/unit/test_norm94_service_button.py normcore/tests/unit/test_form_buttons_i18n.py`; `scripts/with_bench.sh 'bench build --app normcore'`; `check_conventions.py` | 7 passed; build không lỗi; 0 lỗi quy ước. Hook `doctype_js` không có trong hook_registry nên đăng ký JS qua `app_include_js` (NORM-94.json) và `frappe.ui.form.on` |
| T04 | `run-tests --module normcore.api.test_norm_version` | Đã xanh trước khi sửa (hành vi đúng thiết kế FEAT-013): 11 test xanh gồm `test_YC01_new_version_co_can_cap_nhat` |
| T02 (sửa) | `run-tests --app normcore` đầy đủ | 3 test cũ (`test_feat_025_ui`, `test_feat_038_ui`, `test_time_study_ui`, AMD-025-02) đòi `git diff origin/develop -- normcore/api/norm.py` rỗng nên `service_norm_sources` chuyển sang `normcore/api/norm_sources.py` (`normcore.api.norm_sources.service_norm_sources`); test và JS trỏ theo. Lệch nhỏ so TD 2.1a (tên module), không đổi hành vi |
| T05 | `python -m pytest normcore/tests/unit/test_query_fields_v16.py`; `run-tests --app normcore` | Quét thêm order_by, group_by, khóa filters (gồm mã report): không có chỗ vi phạm nào trong mã app, đã xanh trước khi sửa. Frappe bench dev: **15.127.1**. Toàn bộ 2234 test: chỉ 3 lỗi nêu trên, đã sửa |
