# AMD-QTKT-02 — Thêm 5 tập QTKT và đọc được loạt cũ

Theo yêu cầu của chủ dự án ngày 25/12/2026: đưa thêm 5 văn bản để AI đọc khi soạn quy trình. Bổ sung AMD-QTKT-01 (REF-13).

| Văn bản | Số quy trình | Ghi chú |
|---|---|---|
| 1585/QĐ-BYT Xạ trị - Tập 1 | 34 | |
| 1920/QĐ-BYT Kỹ thuật chung - Tập 1 | 95 | Kiểm soát kali và natri máu tách thêm mục 4-2, 5-2 (tăng và hạ) |
| 623/QĐ-BYT Điện quang can thiệp - Tập 1 | 233 | |
| 375/QĐ-BYT Hóa sinh - Tập 3 | 3 | Hiệu lực 01/07/2026 theo Điều 3 |
| 782/QĐ-BYT Gây mê hồi sức | 504 | Số chạy tới 505, tệp gốc không có số 10 |

**Đổi trong bộ đọc** (8 tập cũ tách ra giống hệt trước, chỉ khác dấu cách thừa):
1. Tên quy trình không có số ở đầu dòng: đọc ngược từ dòng "ĐẠI CƯƠNG". Số đứng riêng một dòng được dùng nếu nối tiếp quy trình trước.
2. Sửa lỗi mã phông Ƣ thành Ư; bỏ tiêu đề chạy lặp ở từ 20 trang liên tiếp.
3. PDF: bỏ dấu cách thừa giữa âm tiết ("ph ẫu thu ật"), chỉ khi từ ghép lại có sẵn trong chính văn bản. Không đổi chữ nào.
4. DOCX: bảng nằm đúng quy trình của nó, trước đây dồn hết xuống cuối.

**Nạp lên site:** `git lfs pull` trong `apps/normcore` rồi `bench --site <site> execute normcore.library.import_qtkt.run` (bỏ qua tập đã có). Tập đã nạp trước đây cần lập chỉ mục lại mới hết dấu cách thừa.
