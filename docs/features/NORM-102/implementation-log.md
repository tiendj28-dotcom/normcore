# NORM-102 — Nhật ký hiện thực

- T01: thêm lớp `TestNorm102Bundle` (6 test `test_NORM102_*`). Lệnh: `scripts/with_bench.sh 'bench --site normcore.test migrate; bench --site normcore.test run-tests --app normcore --module normcore.api.test_export --case TestNorm102Bundle'`. Kết quả: đỏ như mong đợi (failures=2, errors=4: thiếu `_bundle_records`, thiếu patch, `get_export_options` trả sai/null).
- T02: `_bundle_records`, `build_bundle` chèn trước xóa sau, `get_export_options` theo bản mới nhất; đổi assertion theo ASM-NORM102-03. Lệnh: run-tests `--module normcore.api.test_export` → 30 tests OK; pytest test_query_fields_v16 + test_export_ui xanh. Commit a52f4c7.
- T03: patch `norm102_dedupe_bundles` + patches.txt; `test_NORM102_patch_don_ban_cu` xanh (cùng lần chạy 30 tests OK). Commit dd77d45.
- T04: `docs/as-built/NORM-102.md`.
- T05: golden_engine, golden_cls, build_rtm (VAN DE: 0), pytest unit+golden 1318 passed (cov 98%), check_conventions rc=0, ruff api/patches sạch, bench run-tests --app normcore toàn bộ exit 0.
