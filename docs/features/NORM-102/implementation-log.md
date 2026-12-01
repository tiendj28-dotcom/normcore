# NORM-102 — Nhật ký hiện thực

- T01: thêm lớp `TestNorm102Bundle` (6 test `test_NORM102_*`). Lệnh: `scripts/with_bench.sh 'bench --site normcore.test migrate; bench --site normcore.test run-tests --app normcore --module normcore.api.test_export --case TestNorm102Bundle'`. Kết quả: đỏ như mong đợi (failures=2, errors=4: thiếu `_bundle_records`, thiếu patch, `get_export_options` trả sai/null).
