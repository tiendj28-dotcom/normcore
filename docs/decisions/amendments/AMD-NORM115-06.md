# AMD-NORM115-06 — Bù mọi chức năng Desk còn thiếu trên `/nc` (T62)

Căn cứ: chủ dự án yêu cầu ngày 30/12/2026, sau khi thấy form thêm dịch vụ trên `/nc` không có ô Chuyên khoa: "Check xem bên desk có gì thì bên site mới phải có những cái đó, không được thiếu một cái gì liên quan tới normcore". AMD-NORM115-05 ghi `/nc` đã đủ chức năng của Desk là chưa đúng; tài liệu này bù phần thiếu.

- **Cách rà**: đọc mọi JS form, danh sách, trang, báo cáo của Desk thuộc Normcore, đối chiếu từng ô, bộ lọc, nút, tự điền, cảnh báo, liên kết với `nc_app`.
- **Phương án**:
  - `api/nc_data.py`: mọi DocType cha tên `NC ...` mà người gọi đọc được đều có danh sách, bộ lọc chuẩn, điều kiện tự thêm (kể cả trường bảng con), chọn cột, xuất Excel, sửa và xóa nhiều dòng, xem mọi trường; lịch sử sửa (Version), bình luận (Comment), tệp đính kèm (File), giao việc (ToDo), thẻ, quan tâm. Ghi vào đúng bảng của Frappe nên Desk đọc được.
  - `api/nc_form.py`: ô chọn lọc theo ô khác, tự điền từ bản ghi liên kết, khóa ô theo điều kiện, bỏ lựa chọn không hợp lệ, `link_filters` của DocType, nhân bản, chỉ dẫn dưới ô.
  - `core/nc_personas.py::OPEN_SCREENS`: màn của vai khác mở được khi Desk cho người đó mở trang, báo cáo hoặc loại dữ liệu tương ứng.
  - Màn "Dữ liệu" (`#du-lieu`); các màn quy trình, định mức, bấm giờ, tính giá, đối soát, so sánh giá, phương án giá, văn bản được bù theo danh sách trong `implementation-log.md`.
- **Quyền**: không đổi ma trận `docs/data-model.md` mục 4. Xuất Excel theo quyền `export`, in theo `print`, xóa theo `delete`. Bình luận, giao việc, quan tâm cần quyền đọc bản ghi; thẻ, tệp đính kèm cần quyền sửa. NC Auditor không ghi được gì, kể cả bình luận.
- **Khác Desk có chủ ý**: giao việc cho người không đọc được bản ghi thì từ chối (Desk tự chia sẻ quyền đọc); chỉ người giao hoặc người được giao đóng được việc.
- **Ảnh hưởng**: không đổi DocType, công thức, `docs/golden/`, `api/norm.py`.
