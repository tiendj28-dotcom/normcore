# NORM-96 — Nhật ký hiện thực

Mọi lệnh bench qua `scripts/with_bench.sh`. Mã sản phẩm không đổi: toàn bộ test mới xanh ngay lần chạy đầu ("xanh trước khi sửa — hành vi đã đúng"), nên T07 là "không cần sửa mã".

| Task | Lệnh | Kết quả |
| :-- | :-- | :-- |
| T01–T06 | `scripts/with_bench.sh 'bench --site normcore.test run-tests --app normcore --module normcore.api.test_price_proposal'` | Lớp `TestNORM96DeptConfirmation` (7 test) và các test cũ: 41 test xanh. Lần chạy đầu có 2 lỗi của chính test mới (`get_doc` không kiểm quyền → dùng `check_permission`; `get_list` của NC Clinician ném `PermissionError`; Norm Set cần quy trình đã ban hành), sửa trong test, không sửa mã. Commit `94dadbe` (T01–T06 chung một commit vì cùng một tệp test) |
| T07 | như trên | Không cần sửa mã sản phẩm |
| T08 | `pytest normcore/tests/unit` xanh; `run-tests --module normcore.tests.test_feat_039` 8 test OK; `test_feat_001` 20 test OK; `core.test_scope_child` 2 test OK; `python3 scripts/check_conventions.py` exit 0 | Xanh, không sửa test cũ |
| T09 | `python3 docs/tools/build_rtm.py docs` | Không có mục "VAN DE" mới |

Kiểm toàn bộ (T10): `scripts/with_bench.sh 'bench --site normcore.test migrate && bench --site normcore.test run-tests --app normcore'` → Ran 2282 tests, OK; pytest unit+golden 1318 passed, độ phủ 98%; golden_engine, golden_cls, build_rtm (VAN DE: 0), check_conventions exit 0.

Ghi chú môi trường: site `normcore.test` mang dữ liệu fixture đã commit từ các lượt test bị ngắt của run khác (NC Item Price, NC Equipment... gây `Duplicate entry` ở mọi test dùng fixture vàng). Quyết định Dev: `bench --site normcore.test reinstall --yes` trong một lần gọi `with_bench.sh` (dưới khóa), rồi migrate và test.
