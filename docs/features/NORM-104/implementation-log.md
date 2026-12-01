# NORM-104 — implementation-log

- T01: thêm `test_H06_thu_ky_rieng_nhan_thong_bao_va_thao_tac`. Test xanh ngay khi chưa sửa mã sản phẩm (mã đã đúng). Lệnh: `scripts/with_bench.sh 'bench --site normcore.test migrate && bench --site normcore.test run-tests --app normcore --module normcore.api.test_procedure_workflow'` → Ran 12 tests, OK.
