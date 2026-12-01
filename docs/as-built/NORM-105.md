# As-Built NORM-105 — YC-07 + H-07: kiểm phần chưa test được

Issue NORM-105 (ISSUE-12). Thiết kế: `docs/features/NORM-105/technical-design.md`; nhật ký: `docs/features/NORM-105/implementation-log.md`; giả định: `docs/decisions/assumptions/NORM-105.md`. Không sửa mã sản phẩm, không đổi quyền; PR chỉ thêm test hồi quy.

## Theo từng yêu cầu
### YC-07 — `apply_action("Phê duyệt", acknowledged_rows=[...])`
- Test: `normcore/api/test_price_proposal.py::TestYC07Acknowledged` (và `TestNORM105YC07`): thiếu dòng → `ValidationError` nêu tên dịch vụ, phiếu giữ "Chờ phê duyệt"; đủ dòng (tên hoặc mã dịch vụ) → phê duyệt, `director_ack` = 1 đúng dòng dưới giá thành; tham số dạng hộp thoại đi qua cùng `apply_action`.

### H-07 — NC Auditor
- Test: `normcore/tests/test_norm94_h07.py` (`TestAuditorXuatHoSo`, `TestAuditorLenhGhi`): xuất danh sách (5 DocType), xuất hồ sơ (Phụ lục II–V, so sánh giá, giải trình, bộ định mức, PDF/DOCX quy trình) kèm đúng +1 sự kiện "Xuất tệp"; 20 lệnh ghi đều `PermissionError`, dữ liệu không đổi.

## Giới hạn
- Giao diện không đổi, không kiểm bằng trình duyệt.
- Runbook trên site nghiệm thu (TD mục 4) do người vận hành chạy sau merge.
- Chạy toàn bộ bench trên site sạch cục bộ không lặp lại; CI PR (toàn bộ) xanh.

Người nghiệm thu: QA (Multica).
