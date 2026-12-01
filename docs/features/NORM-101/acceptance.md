# Nghiệm thu NORM-101 — YC-10: thông báo "chờ …" cũ tự đánh dấu đã đọc

Người kiểm: QA (Multica, Tester iu). Commit đã kiểm: `c6e516f3a40f1c536bc4c1f2902ad42cf30f8f7d` (PR #103).

| Tiêu chí | Bằng chứng | Kết quả |
| :-- | :-- | :-- |
| Ban hành xong thì thông báo "chờ ban hành" hết chưa đọc | `TestNORM101BanHanhDongThongBao` (api/test_procedure_workflow.py); CI "Test trên site Frappe v15" xanh toàn app | Đạt |
| Xác nhận một phần không đóng nhầm khoa khác | `TestNORM101PartialConfirm`; `close_for_doc(users=)` trong `test_notify.py` | Đạt |
| Nhận diện thông báo cũ | `tests/unit/test_notify_stale.py` (pytest 1331 passed trên nhánh, tôi chạy lại) | Đạt |
| Patch đóng thông báo cũ, không đổi `modified`, chạy lại đóng 0 | `tests/test_norm101_patch.py`: tôi chạy trên site sạch `normcore-verify.test` qua with_bench: Ran 1, OK | Đạt |
| golden, conventions, RTM | `golden_engine.py`, `golden_cls.py`, `check_conventions.py` thoát 0; `build_rtm.py docs` không thêm vấn đề mới | Đạt |
| Soát diff test | Chỉ thêm test; không xóa, skip, nới test cũ | Đạt |
| Phạm vi, tài liệu chỉ đọc | 16 tệp đều thuộc NORM-101; không chạm docs chỉ đọc, `.claude`, `.github` | Đạt |
| CI PR #103 | Cả hai job pass ở `c6e516f` | Đạt |
| 10 thông báo hộp thư giamdoc@anbinh.demo; bấm mở đúng chứng từ; `host_name` | Chưa kiểm được: cần dữ liệu site nghiệm thu sau migrate | Chưa kiểm (ngoài PR) |

## Giới hạn của lần kiểm
- Chạy trọn bộ `run-tests` trên site sạch cục bộ không hoàn tất: bench bị khóa bởi NORM-100 quá thời hạn 10 phút của lệnh. Thay bằng: chạy module patch trên site sạch (đạt) và CI của PR chạy toàn bộ test app trên DB sạch cùng commit (đạt).
- Kiểm giao diện bằng trình duyệt với vai trò không quyền và NC Auditor chưa làm: thay đổi không đụng quyền, DocType hay giao diện; chỉ đóng Notification Log.
- Ca biên trưởng hai khoa (price_proposal.py:318) ghi nhận, không chặn; BA đang quyết.
