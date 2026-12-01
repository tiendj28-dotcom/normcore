# Nghiệm thu NORM-105 (QA, Multica)

Commit đã kiểm: `803c3dbcaecb62f0dcd7a13ba9d0569db740b222` (PR #107).

| Tiêu chí | Bằng chứng | Kết quả |
| :-- | :-- | :-- |
| YC-07: đủ dòng → phê duyệt; thiếu dòng → lỗi nêu tên dịch vụ; tham số hộp thoại cùng `apply_action` | Site sạch `normcore-verify.test`: `test_price_proposal` Ran 37 tests OK (gồm `TestNORM105YC07`) | Đạt |
| H-07: NC Auditor xuất danh sách, xuất hồ sơ, mỗi lần +1 sự kiện "Xuất tệp"; 20 lệnh ghi bị chặn | Site sạch: `test_norm94_h07` Ran 4 tests OK | Đạt |
| pytest unit + golden + độ phủ | 1324 passed, 236 subtests; độ phủ 98% | Đạt |
| golden_engine.py, golden_cls.py | exit 0 | Đạt |
| build_rtm.py docs | không lỗi mới (VAN DE chỉ từ tài liệu chỉ đọc có sẵn, giống baseline) | Đạt |
| check_conventions.py | exit 0 | Đạt |
| CI PR #107 | Tài liệu/golden/unit: pass; Test trên site Frappe v15 (toàn bộ): pass | Đạt |
| Soát diff test | 7 tệp, chỉ thêm (+419/−0); không xóa, skip, nới test cũ | Đạt |
| Tài liệu chỉ đọc, mã sản phẩm | Không chạm | Đạt |

## Giới hạn
- Chạy toàn bộ bench trên site sạch cục bộ không lặp lại (CI PR đã chạy toàn bộ và xanh); trên site sạch chỉ chạy hai module test của PR.
- Giao diện không đổi; không kiểm bằng trình duyệt. Runbook site nghiệm thu (TD mục 4) do người vận hành chạy sau merge.
- Test mới chưa assert định dạng số kiểu Việt của giá thành; đã có test riêng `test_price_proposal.py:545`.
