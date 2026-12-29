# NORM-115 — Nhật ký hiện thực

| Task | Lệnh | Kết quả | Commit |
| :-- | :-- | :-- | :-- |
| T01 | `python3 docs/tools/build_rtm.py docs` | `VAN DE: 0` | xem git log |
| T03 | `pytest normcore/tests/unit/test_norm115_submit_check.py`; `scripts/with_bench.sh 'bench --site normcore.test migrate && bench --site normcore.test run-tests --app normcore --module normcore.tests.test_norm115_workflow'` | 3 passed; `OK` (4 test). Môi trường: phải khởi động lại redis cache/queue của bench (cổng 13000/11000) trước khi migrate | xem git log |
| T09 | `pytest normcore/tests/unit/test_norm115_boot.py normcore/tests/unit/test_norm114_personas.py`; `scripts/with_bench.sh 'migrate; run-tests --module normcore.tests.test_norm114_portal'` | 21 passed (lọc `norm115_boot or norm114 or personas`); `OK` (6 test). Thêm `desk_base`, `persona_cards`, `subnav` của `tc`; `get_boot` trả `desk_base`, `persona_cards` | xem git log |
