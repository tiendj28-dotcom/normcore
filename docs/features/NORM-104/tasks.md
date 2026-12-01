# NORM-104 — Danh sách việc

Thiết kế: `technical-design.md` (TD). Mỗi task một commit `NORM-104 Txx: ...`. Mọi lệnh bench qua `scripts/with_bench.sh '<lệnh>'`.

- [x] T01 Test `test_H06_thu_ky_rieng_nhan_thong_bao_va_thao_tac` trong `normcore/api/test_procedure_workflow.py` (TD 2.1, tiêu chí 1–3); không sửa mã sản phẩm (mã đã đúng, ghi "đã xanh trước khi sửa" vào implementation-log) — done-when: `scripts/with_bench.sh 'bench --site normcore.test migrate && bench --site normcore.test run-tests --app normcore --module normcore.api.test_procedure_workflow'` in `OK`
- [x] T02 Kiểm toàn bộ — done-when: `python3 docs/golden/golden_engine.py && python3 docs/golden/golden_cls.py`, `python3 docs/tools/build_rtm.py docs` (VAN DE: 0), `pytest normcore/tests/unit normcore/tests/golden --cov=normcore/costing --cov=normcore/benchmark`, `scripts/with_bench.sh 'bench --site normcore.test run-tests --app normcore'`, `python3 scripts/check_conventions.py` đều xanh

Ngoài PR (người vận hành): runbook TD mục 4 trên site nghiệm thu; kết quả ghi bình luận NORM-104.
