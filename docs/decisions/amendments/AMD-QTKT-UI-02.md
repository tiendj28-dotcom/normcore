# AMD-QTKT-UI-02 — Trang riêng cho phân hệ Quy trình

Theo bản thiết kế "Normcore – Giao diện xây dựng quy trình" (bảng 1 và 9) và yêu cầu của chủ dự án ngày 24/12/2026. Thay điểm "không dựng thanh điều hướng riêng" của AMD-QTKT-UI-01.

- **Vấn đề**: trình soạn nằm trong khung Desk; danh sách quy trình là danh sách gốc của Frappe, khác bản thiết kế.
- **Phương án**: vẫn chạy trên Desk để dùng lại đăng nhập, phân quyền và hộp thoại, nhưng ẩn khung Desk.
  1. `nc_shell.js`: ở `procedure-hub`, `procedure-editor`, `review-queue`, ẩn menu trái và thanh trên của Desk, hiện thanh NormCore (Việc của tôi, Quy trình, Văn bản hướng dẫn).
  2. Trang mới `procedure-hub`: danh sách quy trình; `procedure-hub/tasks`: việc của tôi và dịch vụ của khoa. Vai trò giống trình soạn.
  3. `normcore/api/procedure_hub.py`: ba hàm chỉ đọc, lọc bằng `frappe.get_list` theo quyền và phạm vi khoa.
  4. Theo yêu cầu của chủ dự án ngày 25/12/2026, mục "Quy trình kỹ thuật" (NC Clinical Procedure) giữ nguyên danh sách và form gốc của Desk, không chuyển hướng. Giao diện mới nằm trong nhóm "Trang": Trình soạn quy trình, Danh sách quy trình, Hàng đợi rà soát.
- **Khác bản thiết kế**: "Văn bản hướng dẫn" mở danh sách của Desk; "Soạn quy trình mới" dùng hộp thoại AI hiện có; không có thẻ "đã có hướng dẫn, chưa có quy trình" ở Việc của tôi, các dịch vụ này lọc được bằng nhóm "Chưa có quy trình".
- **Chưa làm**: bảng 2 (Yêu cầu soạn dự thảo), 8 (Hàng đợi rà soát, mới chỉ có khung), Chuẩn bị 1 đến 3.
