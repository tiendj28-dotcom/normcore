# AMD-NORM115-07 — Nhóm việc gấp: 2.1, 2.2, N1 đến N4 (T64 đến T69)

Căn cứ: tệp "Yêu cầu cho Tiến — NormCore" ngày 30/12/2026, mục 2.1, 2.2 và mục 3 (N1 đến N4); chủ dự án giao ngày 30/12/2026: "Sửa cả nhóm gấp. Làm 2.1, 2.2 và N1 đến N4; chưa đụng Nghị định 192".

| Mục | Trước | Sau |
| :-- | :-- | :-- |
| 2.1 (G1, G35) | Phần văn bản trống chỉ là cảnh báo (ASM-NORM115-03) | 7 phần bắt buộc. Phần nào trống thì máy chủ chặn Gửi duyệt, Đồng ý, Thông qua, Ban hành và nêu tên phần đó. Không áp dụng thì ghi "Không có". Từ chối không bị chặn. Bước chưa có nguồn lực vẫn chỉ là cảnh báo |
| 2.2 | Dòng thấp hơn sổ quá ngưỡng không có nhãn riêng | Nhân lực, khấu hao, điện nước thấp hơn sổ quá ngưỡng có nhãn "Thấp hơn sổ, đã phân bổ gián tiếp"; không phải giải trình, không chặn khóa. BR-COST-015 giữ nguyên |
| N1 | Sang màn hình khác thì mất chữ chưa lưu | Hỏi "Còn nội dung chưa lưu", nêu tên phần, bước; chọn Ở lại hoặc Rời đi |
| N2 (T1) | Khung cho dịch vụ xét nghiệm có hai bước trống mô tả, lưu báo `MandatoryError` | Mọi bước có mô tả trước khi lưu. Lỗi hệ thống hiện bằng câu tiếng Việt kèm mã tra cứu, chi tiết nằm ở Error Log |
| N3 (G22) | Báo cáo lấy đầu vào của lần tính nhưng quét toàn viện | Quét đúng phạm vi khoa, dịch vụ của lần tính; dịch vụ lần tính ghi "Lỗi" luôn có mặt |
| N4 (G48) | Danh sách gạch đầu dòng dồn vào một bước; "Nhận định kết quả" ở Kết thúc, "Trả kết quả" ở Thực hiện | Mỗi thao tác một bước; "Nhận định kết quả" ở Thực hiện, "Trả kết quả" ở Kết thúc |

**Ảnh hưởng**: không đổi DocType, quyền, công thức, `docs/golden/`. Quy trình đang chờ duyệt mà còn phần trống thì người duyệt phải Từ chối để người soạn điền. Bản nháp AI tạo trước đó không tự tách lại bước.
