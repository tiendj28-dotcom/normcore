# AMD-QTKT-UI-01 — Bố cục mới của trình soạn quy trình (SCR-DSK-009, 010)

Theo bản thiết kế "Normcore – Giao diện xây dựng quy trình" (các bảng 3 đến 7) do chủ dự án cung cấp ngày 23/12/2026.

- **Vấn đề**: trình soạn hiện cả 8 phần trên một trang dài, căn cứ và ý kiến nằm xa bước đang sửa, lỗi gửi duyệt chỉ hiện sau khi máy chủ từ chối.
- **Phương án**: chỉ sửa lớp giao diện. Không đổi DocType, API, phân quyền, workflow.
  1. Thanh 5 bước Yêu cầu, Soạn, Kiểm tra, Duyệt, Ban hành ở đầu trang. Suy từ trạng thái, không lưu thêm dữ liệu.
  2. Soạn: danh sách phần bên trái, phần đang chọn ở giữa, căn cứ bên phải. Bước xếp theo giai đoạn; kéo thả là phần thêm, nút Lên/Xuống giữ nguyên (AMD-005).
  3. Kiểm tra: chế độ riêng trước khi gửi duyệt, gồm Phải sửa, Cảnh báo, Kiểm tra nhất quán, Đạt. Danh sách "Phải sửa" lặp lại điều kiện của `normcore/procedure/validation.py` ở trình duyệt để báo sớm; máy chủ vẫn là nơi quyết định. Đổi điều kiện ở tệp đó thì phải đổi `blockers` trong `ProcedureEditor.vue`.
  4. Duyệt và ban hành: hàng cấp duyệt, thẻ "Điểm cần xem trước", ý kiến ghi ngay dưới bước, khối "Kết luận" bên phải. Hộp thoại nhập lý do, số quyết định, ngày hiệu lực giữ nguyên.
  5. Màu Medcons khai bằng biến `--nc-*` trong `normcore.css`. Màu chữ và nhãn đạt tối thiểu 4,5:1 ở cả hai giao diện.
  6. Khối "Việc tiếp theo" chỉ còn hiện khi quy trình đã ban hành; lúc soạn và duyệt nội dung đó đã có trong trang.
  7. Bấm một quy trình trong danh sách (SCR-DSK-007) mở thẳng trình soạn. Form gốc vào từ "Xem lịch sử thay đổi".
- **Khác bản thiết kế**: không dựng thanh điều hướng riêng (Desk đã có); "Lịch sử thay đổi" là lối mở form gốc vì chưa có API liệt kê; nhân lực hiện số phút và số người; hàng cấp duyệt không có ngày và tên người vì `get_review` không trả.
- **Chưa làm**: bảng 1 (Việc của tôi), 2 (Yêu cầu soạn dự thảo), 8 (Hàng đợi rà soát).
- **Tệp sửa**: `normcore/public/js/procedure_editor/` (thêm `StepForm.vue`, `ReviewThread.vue`), `normcore/public/css/normcore.css`, `normcore/translations/vi.d/UX-QTKT.csv`, `docs/design.md`.
