# NORM-110 — Danh sách việc

Thiết kế: `technical-design.md` (TD). Nhánh `feat/NORM-110-thu-ky-hoi-dong-demo`. Mỗi task một commit `NORM-110 Txx: ...`. Mọi lệnh bench qua `scripts/with_bench.sh '<lệnh>'`.

- [ ] T01 Test `normcore/core/test_demo_council.py` cho tiêu chí 1–7 (TD 3, 4), viết trước, đỏ — done-when: `scripts/with_bench.sh 'bench --site normcore.test migrate && bench --site normcore.test run-tests --app normcore --module normcore.core.test_demo_council'` báo lỗi import/FAIL (ghi vào implementation-log)
- [ ] T02 Module `normcore/core/demo_council.py::ensure_demo_council_secretary` (TD 2.1) — done-when: lệnh T01 in `OK`
- [ ] T03 Patch `normcore/patches/set_demo_council_secretary.py` + dòng trong `normcore/patches.txt`; test `test_NORM110_patch_khai_bao` trong `normcore/tests/unit/test_hook_registry.py` và test tích hợp gọi `execute()` trong `test_demo_council.py` (TD 2.2, tiêu chí 8) — done-when: `pytest normcore/tests/unit/test_hook_registry.py -k NORM110` xanh và lệnh T01 in `OK`
- [ ] T04 Kiểm toàn bộ — done-when: `python3 docs/golden/golden_engine.py && python3 docs/golden/golden_cls.py`, `python3 docs/tools/build_rtm.py docs` (VAN DE: 0), `pytest normcore/tests/unit normcore/tests/golden --cov=normcore/costing --cov=normcore/benchmark`, `scripts/with_bench.sh 'bench --site normcore.test migrate && bench --site normcore.test run-tests --app normcore'`, `python3 scripts/check_conventions.py` đều xanh

Ngoài PR (sau merge, QA): xác nhận trên staging `council_secretary = thuky.hd@anbinh.demo`; nếu patch báo `no_user` thì chạy `bench --site <site> execute normcore.core.demo_council.ensure_demo_council_secretary` sau khi có user; kiểm luồng TD 3 tiêu chí 9; ghi kết quả vào bình luận NORM-110.
