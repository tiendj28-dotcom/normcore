# Giả định của NORM-116 (phiếu cập nhật v1, đợt 1 và 2)

| Mã | TBD | Việc / căn cứ | Lựa chọn | Chỗ trong mã | Trạng thái |
| :-- | :-- | :-- | :-- | :-- | :-- |
| ASM-NORM116-01 | — | YC-01 | Phần văn bản bị coi là trống khi mọi dòng đều là tên mục của khung (lâm sàng hoặc xét nghiệm), bỏ qua thẻ HTML, hoa thường, dấu cuối dòng. Điền một mục là phần đó không còn trống; các mục còn lại không bị kiểm riêng | `procedure/validation.py` | Áp dụng theo phiếu |
| ASM-NORM116-02 | — | YC-02; sửa ASM-007-01 | Chuyển trạng thái luôn tạo thông báo mới (`repeat=True`). Việc hằng ngày và các thông báo khác giữ chống trùng theo tiêu đề, kể cả đã đọc | `core/notify.py` | Áp dụng theo phiếu |
| ASM-NORM116-03 | — | YC-06; FR-AI-001 | Chỉ giới hạn mục **chọn thêm**. Mục đã được người có quyền xác nhận ánh xạ với dịch vụ vẫn dùng làm nguồn | `api/procedure.py::_extra_sources` | Giả định — chờ xác nhận |
| ASM-NORM116-04 | — | YC-08; sửa ASM-012-09 | Chỉ bộ đang soạn có số phiên bản cao hơn bộ đã khóa mới được mở lại. Đặt ở tệp riêng và nối bằng `override_whitelisted_methods` vì ba test cũ khóa `api/norm.py` (ASM-029-18) | `api/norm_version.py`, `hooks.py` | Áp dụng theo phiếu |
| ASM-NORM116-05 | — | YC-09; FR-LIB-003 | Dòng chỉ có "Điều N", không có chữ nào theo sau, vẫn là tiêu đề: test cũ `test_FR_LIB_003_dieu_khong_co_tieu_de_dung_so_muc` đòi như vậy. Có chữ theo sau thì bắt buộc có dấu chấm hoặc hai chấm | `library/sections.py` | Giả định — chờ xác nhận |
| ASM-NORM116-06 | — | YC-10 | Nạp thử lưu thật trong một điểm khôi phục rồi hoàn tác, nên chạy đúng mọi kiểm tra như khi ghi. Việc hẹn sau khi lưu bị bỏ, email tắt trong lúc thử | `api/importer.py::_discard` | Áp dụng theo phiếu |
