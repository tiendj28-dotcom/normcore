# NORM-113 — Nhật ký hiện thực

Mọi lệnh bench qua `scripts/with_bench.sh`.

| Task | Lệnh | Kết quả |
| :-- | :-- | :-- |
| T01 | `pytest normcore/tests/unit/test_norm113_version.py` | 3 passed |
| T02 | `pytest normcore/tests/unit/test_norm113_number_format.py normcore/tests/unit/test_procedure_printing.py` | Đỏ trước (thiếu `DEFAULT_SEPARATORS`); sau mã 23 passed |
