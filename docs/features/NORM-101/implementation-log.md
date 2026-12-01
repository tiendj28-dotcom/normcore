# NORM-101 — Nhật ký hiện thực

| Task | Lệnh | Kết quả | sha |
| :-- | :-- | :-- | :-- |
| T01 | pytest normcore/tests/unit/test_notify_stale.py --cov=normcore.core.notify_stale | 7 passed, phủ 100% | 5c3cc17 |
| T02 | with_bench run-tests --module normcore.core.test_notify | 11 tests OK | 18a35b1 |
| T03 | with_bench run-tests --module normcore.api.test_price_proposal | đỏ trước sửa (TestNORM101PartialConfirm), sau sửa 35 tests OK | (commit T03) |
| T04 | with_bench run-tests --module normcore.api.test_procedure_workflow | đã xanh trước khi sửa (hành vi đúng từ NORM-94); 13 tests OK | (commit T04) |
| T05 | with_bench migrate && run-tests --module normcore.tests.test_norm101_patch | migrate không lỗi; 1 test OK; execute() lần 2 đóng 0 | (commit T05) |
