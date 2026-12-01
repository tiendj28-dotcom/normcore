# NORM-94 — Nhật ký hiện thực

Bench dev: Frappe (xem T05 cho phiên bản). Mọi lệnh bench qua `scripts/with_bench.sh`.

| Task | Lệnh | Kết quả |
| :-- | :-- | :-- |
| T01 | `scripts/with_bench.sh 'bench --site normcore.test migrate && bench --site normcore.test run-tests --app normcore --module normcore.api.test_price_proposal'` | Trước khi sửa JSON: `test_TC_PRICE_04_truong_khoa_user_permission_nhieu_khoa` đỏ (`has_permission` False với User Permission áp mọi DocType). Sau khi đặt `ignore_user_permissions` cho 5 trường: 27 test xanh |
| T02 | `run-tests --module normcore.api.test_norm` | Test mới đỏ (chưa có API), sau khi thêm `service_norm_sources`: 35 test xanh |
