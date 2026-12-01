# NORM-105 — Danh sách việc

Thiết kế: `technical-design.md` (TD). Mỗi task một commit `NORM-105 Txx: ...`. Mọi lệnh bench qua `scripts/with_bench.sh '<lệnh>'`. Không sửa test cũ; mã sản phẩm chỉ sửa khi test mới đỏ vì lỗi thật (ghi implementation-log).

- [x] T01 YC-07: lớp `TestNORM105YC07` trong `normcore/api/test_price_proposal.py` — phiếu hai dòng dưới giá thành; xác nhận thiếu, xác nhận đủ (trộn tên dòng và mã dịch vụ), tham số dạng hộp thoại (TD 2.1 A, tiêu chí 1–3) — done-when: `scripts/with_bench.sh 'bench --site normcore.test migrate && bench --site normcore.test run-tests --app normcore --module normcore.api.test_price_proposal'` in `OK`
- [x] T02 H-07 xuất hồ sơ và xuất danh sách: `test_H07_auditor_xuat_ho_so_moi_loai`, `test_H07_auditor_xuat_danh_sach` trong `normcore/tests/test_norm94_h07.py`; mỗi lệnh xuất tăng đúng 1 sự kiện "Xuất tệp" đúng người, đúng bản ghi (TD 2.1 B, tiêu chí 4, 5) — done-when: `scripts/with_bench.sh 'bench --site normcore.test migrate && bench --site normcore.test run-tests --app normcore --module normcore.tests.test_norm94_h07'` in `OK`
- [x] T03 H-07 lệnh ghi: `test_H07_auditor_lenh_ghi_bi_chan` với đúng 20 lệnh của TD 2.2 (`len(ops) == 20`), mỗi lệnh `PermissionError`, dữ liệu và nhật ký không đổi (tiêu chí 6) — done-when: như T02 in `OK`
- [ ] T04 Kiểm toàn bộ — done-when: `python3 docs/golden/golden_engine.py && python3 docs/golden/golden_cls.py`, `python3 docs/tools/build_rtm.py docs` (VAN DE: 0), `pytest normcore/tests/unit normcore/tests/golden --cov=normcore/costing --cov=normcore/benchmark`, `scripts/with_bench.sh 'bench --site normcore.test run-tests --app normcore'`, `python3 scripts/check_conventions.py` đều xanh

Ngoài PR (người vận hành): runbook TD mục 4 trên site nghiệm thu; kết quả ghi bình luận NORM-105.
