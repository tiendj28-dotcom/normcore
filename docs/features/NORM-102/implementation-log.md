# NORM-102 — Nhật ký hiện thực

- T01: thêm lớp `TestNorm102Bundle` (6 test `test_NORM102_*`). Lệnh: `scripts/with_bench.sh 'bench --site normcore.test migrate; bench --site normcore.test run-tests --app normcore --module normcore.api.test_export --case TestNorm102Bundle'`. Kết quả: đỏ như mong đợi (failures=2, errors=4: thiếu `_bundle_records`, thiếu patch, `get_export_options` trả sai/null).
- T02: `_bundle_records`, `build_bundle` chèn trước xóa sau, `get_export_options` theo bản mới nhất; đổi assertion theo ASM-NORM102-03. Lệnh: run-tests `--module normcore.api.test_export` → 30 tests OK; pytest test_query_fields_v16 + test_export_ui xanh. Commit a52f4c7.
- T03: patch `norm102_dedupe_bundles` + patches.txt; `test_NORM102_patch_don_ban_cu` xanh (cùng lần chạy 30 tests OK). Commit dd77d45.
- T04: `docs/as-built/NORM-102.md`.
- T05: golden_engine, golden_cls, build_rtm (VAN DE: 0), pytest unit+golden 1318 passed (cov 98%), check_conventions rc=0, ruff api/patches sạch, bench run-tests --app normcore toàn bộ exit 0.
- T06: theo Quyết định BA (ASM-NORM102-03, chọn B): khôi phục nguyên văn assertion cũ trong `test_ho_so_nen_chay_nen_va_loi`, thêm `len(_bundle_records) == 1` bên dưới, thêm bước xóa tệp mồ côi trước lần đóng gói đầu. `git diff origin/develop -- normcore/api/test_export.py` không còn dòng `-` nào. `run-tests --module normcore.api.test_export` xanh hai lần liên tiếp (30 OK mỗi lần). As-Built đã sửa.
- T05 (chạy lại): golden 0, build_rtm VAN DE 0, pytest 1324 passed (cov 98%), check_conventions 0, ruff sạch. `run-tests --app normcore` toàn bộ: 48 test AI lỗi do site dùng chung thiếu bản ghi NC Prompt Template (DoesNotExistError, không liên quan export); chạy lại patch `add_default_prompt_templates` rồi chạy riêng 9 module AI đó: tất cả OK.
