# AMD-NORM115-08 — Các mục không gấp (T70 đến T73)

Căn cứ: tệp "Yêu cầu cho Tiến — NormCore" ngày 30/12/2026, mục 5, 6; chủ dự án giao ngày 30/12/2026: "Viết test tự động cho N1 rồi làm tiếp các mục không gấp; chưa đụng Nghị định 192".

| Mục | Sau khi sửa |
| :-- | :-- |
| N6 | Tìm kiếm mở đúng màn theo loại bản ghi, không theo riêng tên trạng thái |
| N8 | Đồng hồ bấm giờ đang chạy mà sang bước khác thì hỏi: ở lại, dừng và ghi ca, hoặc bỏ số đo |
| N9 | Bộ định mức trống hoặc lệch quy trình thì không xác nhận chuyên môn được; máy chủ chặn, màn hình nêu lý do |
| N10 | Tiến độ từng khoa gồm cả khoa có quy trình mà dịch vụ chưa khai khoa; có dòng "Chưa gắn khoa" và dòng toàn viện; đếm riêng quy trình đã ban hành chưa đến ngày hiệu lực |
| N11 | Danh sách tìm thêm văn bản không còn báo trống khi đã có kết quả |
| N12 | Dòng nhân công điền sẵn đơn vị "phút"; nêu hết các ô bắt buộc còn thiếu một lần |
| N13 | Tìm thêm mục văn bản xếp mục khớp tên lên đầu |
| N15 | Số đếm và nhãn từng dòng kết quả tính giá cùng một nguồn; bấm nhãn để đọc lý do |
| N16 | Danh sách bộ tham số ghi "Sửa được" đúng với việc form có cho sửa hay không |
| N17 | Đổi NC Settings, NC AI Settings ghi Nhật ký: ai, lúc nào, giá trị cũ và mới. Khóa AI chỉ ghi "đã đổi" |
| N18 | Kết luận của hội đồng hiện ở màn xem và hộp Ban hành |
| L4 | Câu tóm tắt phương án giá tách dòng thấp hơn giá thành thật và dòng thấp do làm tròn |
| L6 | Bảng giải trình gom chi phí trực tiếp theo bước, nhãn phân bổ bằng tiếng Việt |
| G38, C1, C3, C12 | Tiêu đề không lặp phiên bản; hiện tên thay mã; bỏ mã nội bộ khỏi nhãn và thông báo |
| C10 | Danh sách dịch vụ lọc được theo khoa |
| Khác | Khung Thông báo đóng khi đổi màn; hàng chờ hội đồng chỉ ghi "chờ bạn quyết định" với người có nút; gọi thống nhất "Phân tích độ nhạy" |

**Ảnh hưởng**: không đổi DocType, quyền, công thức, `docs/golden/`. API chỉ thêm khóa trả về, giữ nguyên khóa cũ. Bộ định mức trống đã xác nhận trước đó không bị đổi trạng thái; màn khóa chỉ cảnh báo.
