# NORM-101 — Nhật ký hiện thực

| Task | Lệnh | Kết quả | sha |
| :-- | :-- | :-- | :-- |
| T01 | pytest normcore/tests/unit/test_notify_stale.py --cov=normcore.core.notify_stale | 7 passed, phủ 100% | 5c3cc17 |
| T02 | with_bench run-tests --module normcore.core.test_notify | 11 tests OK | 18a35b1 |
| T03 | with_bench run-tests --module normcore.api.test_price_proposal | đỏ trước sửa (TestNORM101PartialConfirm), sau sửa 35 tests OK | (commit T03) |
| T04 | with_bench run-tests --module normcore.api.test_procedure_workflow | đã xanh trước khi sửa (hành vi đúng từ NORM-94); 13 tests OK | (commit T04) |
| T05 | with_bench migrate && run-tests --module normcore.tests.test_norm101_patch | migrate không lỗi; 1 test OK; execute() lần 2 đóng 0 | (commit T05) |
| T06 | python3 docs/tools/build_rtm.py docs | thoát 0, không thêm cảnh báo mới; có docs/as-built/NORM-101.md | (commit T06) |
| T07 | pytest unit+golden --cov | 1331 passed, 236 subtests; costing/benchmark phủ 98% | (commit T07) |
| T07 | golden_engine, golden_cls, check_conventions | đều thoát 0 | (commit T07) |
| T07 | with_bench migrate && run-tests --app normcore (2 lần) | migrate OK. Toàn bộ: 12 fail, 421 error, giống hệt hai lần; mọi lỗi là trùng khóa dữ liệu (DG-GANG, QT-DV-TEST-A…v1), NC Settings approval_reminder_days = 0 do dữ liệu commit trên site dùng chung lúc 17:53–17:57 từ lần chạy khác (test_home, test_nc_costing_run_lock). Không dính mã NORM-101; các mô-đun đụng tới (test_notify, test_price_proposal, test_procedure_workflow, test_norm101_patch) xanh khi chạy riêng. Chờ CI (DB sạch) làm bằng chứng toàn bộ. | (commit T07) |
