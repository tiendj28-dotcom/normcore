# NORM-104 — implementation-log

- T01: thêm `test_H06_thu_ky_rieng_nhan_thong_bao_va_thao_tac`. Test xanh ngay khi chưa sửa mã sản phẩm (mã đã đúng). Lệnh: `scripts/with_bench.sh 'bench --site normcore.test migrate && bench --site normcore.test run-tests --app normcore --module normcore.api.test_procedure_workflow'` → Ran 12 tests, OK.
- T02: golden_engine, golden_cls chạy được; `build_rtm.py docs` → VAN DE: 0; pytest unit+golden: 1318 passed, độ phủ 98%; `scripts/with_bench.sh 'bench --site normcore.test run-tests --app normcore'` → Ran 2276 tests, OK; `check_conventions.py` rc=0.
