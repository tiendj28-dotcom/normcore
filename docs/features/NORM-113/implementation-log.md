# NORM-113 — Nhật ký hiện thực

Mọi lệnh bench qua `scripts/with_bench.sh`.

| Task | Lệnh | Kết quả |
| :-- | :-- | :-- |
| T01 | `pytest normcore/tests/unit/test_norm113_version.py` | 3 passed |
| T02 | `pytest normcore/tests/unit/test_norm113_number_format.py normcore/tests/unit/test_procedure_printing.py` | Đỏ trước (thiếu `DEFAULT_SEPARATORS`); sau mã 23 passed |
| T03 | `scripts/with_bench.sh 'bench --site normcore.test migrate; bench --site normcore.test run-tests --app normcore --module normcore.tests.test_norm113_print_numbers'` | Lần đầu đỏ: dòng nguồn lực nhân lực phải có đơn vị "phút" (sửa fixture test); sau đó 5 test OK (get_versions, HTML in, PDF, DOCX, `#,###.##`). `test_procedure_docx` nằm trong lần chạy toàn bộ T04 |
| T04 | golden_engine, golden_cls, `build_rtm.py docs` (VAN DE: 0), `pytest normcore/tests/unit normcore/tests/golden --cov=...` (1390 passed, cov 98%), `scripts/with_bench.sh 'bench --site normcore.test migrate; bench --site normcore.test run-tests --app normcore'` (Ran 2392 tests, OK), `check_conventions.py` (exit 0) | Xanh |
