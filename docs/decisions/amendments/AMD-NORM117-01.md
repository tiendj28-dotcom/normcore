# AMD-NORM117-01 — Phiếu cập nhật v1, đợt 3 và 4

Căn cứ: "NormCore, yêu cầu cập nhật v1" mục 4 và 5; chủ dự án giao ngày 31/12/2026.

**Vấn đề**: thiết kế của FEAT-040 chưa có liên kết từ bộ mức phụ cấp tới văn bản, cho đơn vị khai tiền ăn phiên trực, và không cho bỏ trống nhóm tự chủ đã khai. Tám loại bản ghi dùng chung một bộ đếm mã.

| Mục | Sau khi sửa |
| :-- | :-- |
| YC-12 | `NC Allowance Rate Set.meal_support` chỉ có nghĩa với bộ mức nhà nước. Bộ mức của đơn vị luôn lưu 0; số đã lưu trước đây không được dùng khi tính |
| YC-14 | Thêm `NC Allowance Rate Set.legal_document` (Link NC Legal Document), tự điền khi thư viện có văn bản cùng số hiệu |
| YC-16 | NC Admin trả `NC Settings.autonomy_group` về trống được, bắt buộc nhập lý do mới; số, ngày văn bản và hạng cơ sở xóa cùng |
| YC-24 | Bỏ ô `NC Costing Parameter Set.is_locked` khỏi giao diện mới; trên Desk chỉ hiện khi được tích. Trường giữ lại vì `is_in_use` còn đọc |
| YC-30 | Tám loại khai mã kiểu `format:…{####}` có bộ đếm riêng, xem `core/numbering.py`. Mẫu mã và mã cũ không đổi |

**Công thức**: chỉ YC-12 đổi cách lấy tiền ăn trong hệ số quỹ trực (BR-COST-019), đúng như phiếu yêu cầu. `docs/golden/` không đổi; bộ dữ liệu vàng không có trường hợp đơn vị khai tiền ăn.

**Di chuyển dữ liệu**: `patches/link_rate_set_legal_document.py`, `patches/separate_record_counters.py`. Chạy lại không đổi gì thêm.

**Ảnh hưởng FEAT khác**: FEAT-040 (ASM-040-08, ASM-040-09 thay bằng ASM-NORM117-01, 02).
