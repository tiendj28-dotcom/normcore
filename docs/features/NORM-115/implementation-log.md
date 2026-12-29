# NORM-115 — Nhật ký hiện thực

| Task | Lệnh | Kết quả | Commit |
| :-- | :-- | :-- | :-- |
| T01 | `python3 docs/tools/build_rtm.py docs` | `VAN DE: 0` | xem git log |
| T03 | `pytest normcore/tests/unit/test_norm115_submit_check.py`; `scripts/with_bench.sh 'bench --site normcore.test migrate && bench --site normcore.test run-tests --app normcore --module normcore.tests.test_norm115_workflow'` | 3 passed; `OK` (4 test). Môi trường: phải khởi động lại redis cache/queue của bench (cổng 13000/11000) trước khi migrate | xem git log |
| T09 | `pytest normcore/tests/unit/test_norm115_boot.py normcore/tests/unit/test_norm114_personas.py`; `scripts/with_bench.sh 'migrate; run-tests --module normcore.tests.test_norm114_portal'` | 21 passed (lọc `norm115_boot or norm114 or personas`); `OK` (6 test). Thêm `desk_base`, `persona_cards`, `subnav` của `tc`; `get_boot` trả `desk_base`, `persona_cards` | xem git log |
| T04 | `pytest normcore/tests/unit/test_norm115_review_history.py`; `scripts/with_bench.sh 'bench --site normcore.test run-tests --app normcore --module normcore.tests.test_norm115_workflow'` | 4 passed; `OK` (8 test): thành viên không phải thư ký thấy hàng chờ, `actions == []`, ghi được ý kiến; thư ký có Thông qua, Từ chối; NC Clinician bị PermissionError; hai lần từ chối cho `returns` đúng cấp | xem git log |
| T05 | `scripts/with_bench.sh 'bench --site normcore.test run-tests --app normcore --module normcore.tests.test_norm115_workflow'` | `OK` (9 test); `sections_html` không còn `<script>` | xem git log |
| T18 | `pytest normcore/tests/unit/test_norm115_ai_split.py normcore/tests/unit -k "split_steps or ai_draft"` | 29 passed (lọc); cả `normcore/tests/unit` xanh. Tệp mẫu chép từ `mau-g48-2633-qt10-steps.txt`: 9 bước, 6 bước Thực hiện đúng thứ tự | xem git log |
| T06 | `pytest normcore/tests/unit/test_norm115_audit_labels.py`; `scripts/with_bench.sh 'migrate; run-tests --module normcore.tests.test_norm115_audit'` | 3 passed; `OK` (5 test): thêm bước sinh đúng một sự kiện "Sửa nội dung"; `get_events(order="desc", limit=1)` trả sự kiện mới nhất; `count_events` khớp; từ chối có `event_label` "Từ chối (cấp trưởng khoa)" | xem git log |
