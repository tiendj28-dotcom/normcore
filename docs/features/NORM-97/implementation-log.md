# NORM-97 — Nhật ký hiện thực

| Task | Lệnh | Kết quả | Commit |
| :-- | :-- | :-- | :-- |
| T01 | pytest normcore/tests/unit/test_benchmark_reference.py | 20 passed (7 test mới đỏ trước khi cài) | (xem git log) |
| T02, T03 | `scripts/with_bench.sh '... run-tests --module normcore.api.test_price_compare'` | CHƯA XANH trên bench dev: 22/22 lỗi ở `setUp` (`UniqueValidationError NC Item Price DG-GANG`), do dữ liệu golden bị commit sót lúc 2026-12-01 17:53 trên site `normcore.test` (không thuộc NORM-97). Test pure (pytest) của T01, T03, T04 xanh. Chờ CI sạch / Lead xử lý site. | — |
| T04 | `pytest normcore/tests/unit/test_norm94_price_compare_ui.py normcore/tests/unit/test_norm97_price_compare_ui.py` | 7 passed; `check_conventions.py` 0 lỗi; `bench build` chưa chạy | — |
| T05 | `python3 docs/tools/build_rtm.py docs` | VAN DE: 0 | — |
| T02, T03 (bench) | run-tests --module normcore.api.test_price_compare / test_price_proposal | 22 OK / 36 OK (site đã sạch); CI lần trước chỉ lỗi test thiếu BV-N81-3, đã sửa | (xem git log) |
| T06 | golden, build_rtm, pytest unit+golden (1339 passed, cov 98%), check_conventions, CI PR #104 head 9c11892 (2314 test site Frappe) | xanh | (xem git log) |
