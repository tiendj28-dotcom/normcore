# NORM-103 — Nhật ký thực hiện

| Task | Lệnh | Kết quả | sha |
| :-- | :-- | :-- | :-- |
| T01, T02 | `scripts/with_bench.sh 'bench --site normcore.test migrate && bench --site normcore.test run-tests --app normcore --module normcore.api.test_norm103_versioning'` | Các ca `create_norm_set` và `new_version` xanh ngay trước khi sửa mã (hành vi sẵn đúng). | 377829b |
| T03 | cùng lệnh, thêm `test_norm_version`, `test_procedure_norm_flag` | **Đỏ trước khi sửa:** `test_NORM103_khoa_bo_moi_go_co_bo_cu`: `AssertionError: Tuples differ: ('Đã thay thế', 1) != ('Đã thay thế', 0)`. Sau khi thêm `old.needs_update = 0` trong `lock_norm_set`: 9 test OK, `test_norm_version` 11 OK, `test_procedure_norm_flag` 3 OK. | 377829b |
| T04 | cùng lệnh T01 | Patch `clear_replaced_needs_update` + `patches.txt`; migrate không lỗi; `test_NORM103_patch_go_co_bo_thay_the` xanh (chạy hai lần). | 377829b |
| T05 | `bench version` | Frappe 15.127.1 (bench dev không có site v16; chưa chạy được ở v16, xem As-Built). | — |
| T06 | — | `docs/as-built/NORM-103.md`. | 377829b |
| T07 | golden_engine, golden_cls, build_rtm (VAN DE: 0), `pytest normcore/tests/unit normcore/tests/golden --cov=...` (1318 passed, cov 98%), `scripts/with_bench.sh 'bench --site normcore.test migrate && bench --site normcore.test run-tests --app normcore'` (Ran 2284 tests, OK), `check_conventions.py` (thoát 0) | Xanh. | — |
