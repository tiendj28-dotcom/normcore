# Danh sách 93 việc sau rà soát giao diện /nc ngày 29/12/2026

> Phụ lục A của phiếu `AMD-NORM115-01.md` (AMD-NORM115-01). Chép từ bảng task ngày 29/12/2026, bản 10, xếp theo đợt và gói việc của phiếu.
> Bối cảnh, bằng chứng và kịch bản thử của từng việc: `AMD-NORM115-01-ra-soat.md`. Mã L, G, K, D, T, C là mã của tài liệu rà soát, không phải mã FR.
> Mức: Cao, Trung bình, Thấp. Loại: Lỗi, Cải tiến, Chức năng mới, Cần kiểm tra, Dọn dữ liệu.

## Đợt 1

### Gói 1A — Luồng soạn và duyệt quy trình (9 việc)

| Mã | Mức | Loại | Việc cần làm | Màn hình | Hiện tượng | Kết quả mong muốn |
| :-: | :-: | :-- | :-- | :-- | :-- | :-- |
| G1 | Cao | Lỗi | Chặn gửi duyệt khi quy trình chưa đủ nội dung | #bs.soan/QT-THU-F002-B-K01-v1 | Gửi được khi 5/7 phần còn trống và các bước chưa có nguồn lực. Đã thử lúc 14:33: /nc chỉ chặn khi chưa có bước ở giai đoạn Thực hiện hoặc còn đề xuất AI chưa xử lý | Kiểm tra trước khi gửi và liệt kê mục còn thiếu. Trình soạn Desk đã có màn Kiểm tra (chặn khi thiếu bước Thực hiện), dùng lại cho /nc |
| G2 | Cao | Cải tiến | Gửi duyệt chạy ngay, không hỏi lại, không rút lại được | #bs.soan | Bấm “Gửi trưởng khoa” là chuyển trạng thái ngay; người soạn không có nút rút lại | Hộp xác nhận trước khi gửi; cho rút lại khi trưởng khoa chưa xử lý |
| G4 | Cao | Cải tiến | Bước không sửa và không sắp lại được | #bs.soan | Bước xếp theo thứ tự nhập (Thực hiện, Chuẩn bị, Kết thúc), không theo giai đoạn; mỗi bước chỉ có nút Xóa | Thêm nút Sửa và đổi thứ tự; tự xếp theo giai đoạn Chuẩn bị, Thực hiện, Kết thúc |
| G9 | Cao | Lỗi | Người soạn không thấy lý do bị từ chối | #bs.soan/QT-THU-F002-B-K01-v1 | Trưởng khoa từ chối, bản ghi về “Nháp” nhưng không hiện lý do, không có dấu bị trả lại | Hiện khung “Bị trả lại”: lý do, người trả, thời gian. Lý do đã được lưu, Desk có hiện ở dòng hoạt động; /nc chỉ cần hiển thị |
| G13 | Cao | Lỗi | Hàng chờ hội đồng trống dù có quy trình chờ thẩm định | #hd.td | Hàng chờ hội đồng trên /nc chỉ hiện với người đang được đặt làm Thư ký hội đồng trong Tham số vận hành. Tài khoản có vai Thành viên hội đồng thấy trống, trên trình soạn Desk báo “Bước này không cần bạn thao tác”. Khi đặt tạm Administrator làm thư ký thì hiện đủ 6 quy trình và thao tác được. Không nơi nào cho biết ai đang giữ việc | Thành viên hội đồng có danh sách quy trình để ghi ý kiến; màn hình ghi rõ thư ký nào đang giữ việc kết luận; quản trị chuyển việc được khi thư ký vắng |
| G32 | Cao | Lỗi | “Thông qua” của hội đồng chạy ngay, dễ bấm nhầm quy trình kế tiếp | #hd.td | Bấm Thông qua là chuyển ngay sang Chờ ban hành, không hỏi lại, không cần ý kiến hay kết luận. Danh sách dồn lên ngay, nút Thông qua của quy trình kế tiếp nằm đúng chỗ vừa bấm | Hộp xác nhận có tên quy trình và ô kết luận; không dồn dòng khi con trỏ còn ở đó |
| G35 | Cao | Lỗi | Cả chuỗi duyệt cho qua quy trình gần như trống | #tk.duyet, #hd.td, #gd.qd | QT-THU-F002-B-K01-v1 có 5/7 phần trống, bước chưa có nguồn lực, hội đồng không ghi ý kiến nào, vẫn được đồng ý, thông qua và ban hành | Kiểm tra nội dung tối thiểu ở từng cấp; người duyệt thấy danh sách mục còn thiếu trước khi quyết định. Làm cùng G1 |
| G41 | Cao | Lỗi | Hiện lý do và cấp từ chối khi hội đồng hoặc giám đốc trả lại | `#bs.soan/<mã>`, #bs.ds | Hội đồng từ chối lúc 14:34 và giám đốc từ chối lúc 14:35 trên QT-THU-N51-A-K01-v1: quy trình về thẳng “Nháp” của người soạn. Người soạn không thấy lý do, không biết cấp nào trả lại. Danh sách #bs.ds không có nhóm quy trình bị trả lại | Như G9, áp dụng cho cả ba cấp: khung “Bị trả lại” ghi cấp, người, thời điểm, lý do; thêm tab “Bị trả lại” ở danh sách |
| L3 | Cao | Lỗi | Nội dung nhập từ Desk hiện thẻ HTML thô | `#bs.soan/<mã quy trình>` | Hiện `<p>Quy trình demo BV An Bình.</p>`. Nội dung nhập trên /nc thì hiện đúng | Hiện văn bản đã định dạng, không lộ thẻ HTML |

### Gói 1B — Nhật ký (3 việc)

| Mã | Mức | Loại | Việc cần làm | Màn hình | Hiện tượng | Kết quả mong muốn |
| :-: | :-: | :-- | :-- | :-- | :-- | :-- |
| L2 | Cao | Lỗi | Nhật ký: danh sách mặc định bị cắt, không phân trang | #ks.nk | Mở mặc định, sự kiện mới nhất là 30/11/2026 20:11. Lọc từ 01/12/2026 mới thấy sự kiện đến 29/12 | Mặc định hiện sự kiện mới nhất trước; có phân trang hoặc nút tải thêm |
| G3 | Cao | Lỗi | Nhật ký không ghi việc lưu nội dung và thêm bước | #ks.nk | Lưu 2 phần nội dung và thêm 3 bước không tạo dòng nhật ký nào | Ghi mọi thay đổi nội dung, bước, nguồn lực: ai, lúc nào, sửa gì |
| G10 | Cao | Lỗi | Nhật ký không ghi lý do và không gọi tên sự kiện từ chối | #ks.nk | Chỉ ghi “Chờ trưởng khoa duyệt → Nháp” | Ghi sự kiện “Từ chối” kèm lý do |

### Gói 1C — Định mức và bấm giờ (2 việc)

| Mã | Mức | Loại | Việc cần làm | Màn hình | Hiện tượng | Kết quả mong muốn |
| :-: | :-: | :-- | :-- | :-- | :-- | :-- |
| G15 | Cao | Lỗi | “Ghi ca” bấm giờ lỗi khi nhập chức danh | #dd.phieu/BG-THU-N51-B-K01-0116 | Gõ chức danh theo tên đang hiện “THU Điều dưỡng” thì báo “Không thể tìm thấy Hàng #5: Chức danh: THU Điều dưỡng”; ca không được ghi. Ô này cần mã (THU-DD) nhưng màn hình chỉ hiện tên | Chức danh là ô chọn, điền sẵn theo nhân lực của bước; thông báo lỗi dễ hiểu |
| G33 | Cao | Cải tiến | Xác nhận chuyên môn và Khóa bộ định mức chạy ngay, không hỏi lại | #tk.dm, #tc.kh | Bấm “Xác nhận chuyên môn” và bấm “Khóa” đều chạy ngay sau một lần bấm; khóa xong không còn sửa được | Hộp xác nhận nêu rõ hậu quả trước khi khóa |

### Gói 1D — Tính giá và phương án giá (5 việc)

| Mã | Mức | Loại | Việc cần làm | Màn hình | Hiện tượng | Kết quả mong muốn |
| :-: | :-: | :-- | :-- | :-- | :-- | :-- |
| L4 | Cao | Lỗi | Làm tròn xuống 100 đ làm giá thấp hơn giá thành | #tc.gia.pa/PAG-2026-106 | Có 3/6 dịch vụ bị gắn cờ “Dưới giá thành” chỉ do làm tròn: 91.942 → 91.900; 46.329 → 46.300; 29.244 → 29.200 | Giá làm tròn không thấp hơn giá thành: làm tròn lên hoặc cho chọn quy tắc làm tròn |
| L5 | Cao | Lỗi | Thẻ “Đã duyệt giá” hiện 0 | #gd.tq, #tc.nay | Thẻ hiện 0 trong khi có 4 phương án “Đã duyệt” và 1 “Đã được cấp thẩm quyền duyệt” | Thẻ đếm đúng số phương án đã duyệt |
| L6 | Cao | Lỗi | Màn Giải trình giá: mã tiếng Anh, cơ cấu không đủ 100% | #tk.gt/SC-00048 | Hiện mã LABOR, DRUG_SUPPLY, UTILITY, MANAGEMENT, LABOR_MIN, DIRECT_COST, VOLUME. Bảng “Chi phí trực tiếp theo bước” không chia theo bước. “Cơ cấu giá thành” chỉ cộng 38,9%, thiếu phần phân bổ 72.321 đ | Tên tiếng Việt; bảng chia theo từng bước; cơ cấu cộng đủ 100%, gồm cả chi phí phân bổ |
| G21 | Cao | Cải tiến | “Khóa lần tính” và “Chạy tính giá” chạy ngay, không hỏi lại | #tc.tg.kq | Bấm “Khóa lần tính” là khóa ngay, sau đó không còn thao tác chạy hoặc khóa; không có hộp xác nhận. “Chạy tính giá” cũng chạy ngay | Hộp xác nhận nêu rõ hậu quả trước khi khóa; xác nhận trước khi chạy |
| T8 | Cao | Cải tiến | Thêm menu con cho 10 màn hình Tài chính kế toán | Menu Tài chính kế toán | Số liệu kế toán, Sản lượng và phân bổ, Cận lâm sàng và xuất kho, Dữ liệu còn thiếu, Thử giả định, So hai lần tính, Đối soát vật chất và sản lượng, Giá tham chiếu, Phương án giá, Xuất hồ sơ chỉ mở được qua Bản đồ nghiệp vụ | Thanh mục con dưới Đầu vào, Tính giá, Đối soát, So sánh và giá |

### Gói 1E — Toàn bộ /nc (2 việc)

| Mã | Mức | Loại | Việc cần làm | Màn hình | Hiện tượng | Kết quả mong muốn |
| :-: | :-: | :-- | :-- | :-- | :-- | :-- |
| L1 | Cao | Lỗi | Sửa màn So sánh phiên bản đang in JSON thô | #tk.ss | Chọn v2 và v3 của QT-AB-NGO-THAYBANG-AB-NGOAI: kết quả in { added: 0, removed: 0, changed: 0 } phần, … bước, … nguồn lực | Hiện câu chữ: thêm x, bỏ y, sửa z cho phần, bước, nguồn lực; kèm danh sách chỗ khác nhau |
| G26 | Cao | Lỗi | Liên kết “Mở trên Desk” rơi về trang chủ | Mọi liên kết Desk trên /nc | Mở trực tiếp /app/nc-clinical-procedure/QT-THU-F002-B-K01-v1, /app/procedure-editor/… và /desk/procedure-editor/… đều về trang chủ /normcore, không mở bản ghi. 34 màn hình /nc đang dựa vào các liên kết này | Liên kết mở đúng bản ghi hoặc đúng màn hình đích |

### Gói 1F — AI soạn dự thảo (1 việc)

| Mã | Mức | Loại | Việc cần làm | Màn hình | Hiện tượng | Kết quả mong muốn |
| :-: | :-: | :-- | :-- | :-- | :-- | :-- |
| G48 | Cao | Lỗi | AI tách phần tiến hành thành từng bước riêng | Desk › Soạn quy trình mới; #bs.soan/QT-28.10-K01-v1 | Dự thảo AI cho dịch vụ 28.10 (nguồn 2633/QĐ-BYT, quy trình 10): bước S001 “Các bước thực hiện” chứa cả 6 thao tác (làm tiêu bản, cố định, pha Giemsa, nhuộm, rửa, soi kính) trong một ô mô tả, còn sót tiêu đề bảng “Các bước Nội dung” hai lần. Định mức gắn theo bước nên không tách được thời gian và vật tư cho từng thao tác | Mỗi dòng của bảng “Các bước” trong hướng dẫn thành một bước riêng, đúng thứ tự; bỏ chữ tiêu đề bảng |

## Đợt 2

### Gói 2A — Trình soạn và các màn duyệt (16 việc)

| Mã | Mức | Loại | Việc cần làm | Màn hình | Hiện tượng | Kết quả mong muốn |
| :-: | :-: | :-- | :-- | :-- | :-- | :-- |
| L7 | Trung bình | Lỗi | Báo “Còn thiếu: dịch vụ và khoa” dù đã chọn sẵn dịch vụ | `#bs.moi/<mã dịch vụ>` | Mở từ một dịch vụ, dịch vụ đã điền sẵn nhưng vẫn báo thiếu cả hai. Gặp lại với THU-F002-B (G8) | Chỉ báo mục còn thiếu thật, ví dụ “Còn thiếu: khoa” |
| G8 | Trung bình | Lỗi | Trùng L7: báo thiếu dịch vụ dù đã chọn | #bs.moi/THU-F002-B | Gặp lại lỗi L7; chọn khoa xong thông báo mới đúng | Xử lý chung với L7 |
| L8 | Trung bình | Lỗi | Màn soạn quy trình khi chưa chọn bản ghi báo sai | #bs.soan | Hiện “Quy trình không còn sửa được” và nút Gửi trưởng khoa dù chưa chọn quy trình nào | Hiện danh sách bản nháp hoặc hướng dẫn chọn quy trình; ẩn nút gửi |
| G5 | Trung bình | Cải tiến | Nút “Thêm bước” không cho biết trường bắt buộc | #bs.soan | Nút chỉ bật khi có cả Tên bước và Mô tả; không có dấu bắt buộc, không báo lý do nút bị mờ | Đánh dấu * trường bắt buộc; báo rõ còn thiếu gì |
| G6 | Trung bình | Cải tiến | Trang tải lại và nhảy lên đầu sau mỗi lần lưu | #bs.soan | Sau “Lưu các phần” hoặc “Thêm bước”, trang tải lại và cuộn về đầu | Giữ nguyên vị trí đang làm; chỉ cập nhật phần vừa đổi |
| G7 | Trung bình | Cải tiến | Ô nhập bước quá hẹp | #bs.soan | Tên bước và Mô tả bị cắt chữ | Ô rộng hơn; Mô tả là ô nhiều dòng |
| G12 | Trung bình | Cải tiến | Nút “Xem” của trưởng khoa mở màn của người soạn | #tk.duyet | Màn xem là #bs.soan, không có nút Đồng ý, Từ chối; phải quay lại hàng chờ | Màn xem riêng cho người duyệt, có sẵn Đồng ý và Từ chối |
| G14 | Trung bình | Cải tiến | Nút “Đồng ý” của trưởng khoa chạy ngay, không hỏi lại | #tk.duyet | Bấm là chuyển ngay sang hội đồng; nút “Từ chối” thì có hộp thoại | Hộp xác nhận, có ô ý kiến tùy chọn |
| G24 | Trung bình | Cải tiến | Gửi lại sau khi bị từ chối không có dấu vết | #tk.duyet | Gửi lại QT-THU-F002-B-K01-v1: trưởng khoa không thấy đây là lần gửi lại, không thấy lý do lần trước | Hiện “Gửi lại lần 2” kèm lý do từ chối trước đó |
| G36 | Trung bình | Cải tiến | Hộp Ban hành và Thu hồi không ghi tên quy trình | #gd.qd, #gd.ds | Tiêu đề hộp chỉ là “Ban hành quy trình”, “Thu hồi quy trình”; không có mã, tên dịch vụ, khoa, phiên bản | Hiện tên dịch vụ, khoa, phiên bản của quy trình đang xử lý ngay trong hộp |
| G37 | Trung bình | Cải tiến | Danh sách quy trình của Giám đốc thiếu cột và thiếu bộ lọc | #gd.ds | Không có cột số quyết định, ngày hiệu lực. Bộ lọc chỉ có Tất cả, Nháp, Chờ trưởng khoa, Đã ban hành; thiếu Chờ hội đồng, Chờ ban hành, Đã thu hồi | Thêm hai cột này và đủ các trạng thái trong bộ lọc |
| G38 | Thấp | Lỗi | Lỗi hiển thị nhỏ ở các màn duyệt | #tk.dm, #hd.td, #gd.qd, #tc.kh | Sau khi xác nhận chuyên môn, thanh dưới vẫn ghi “đủ điều kiện xác nhận chuyên môn”. Cột Quy trình lặp phiên bản “QT-…-v1 · v1”. Các nút Xem, Thông qua, Từ chối dính liền nhau | Cập nhật câu trạng thái; bỏ phần lặp; thêm khoảng cách giữa các nút |
| G39 | Trung bình | Lỗi | Hiện lỗi ngay cạnh nút Gửi trưởng khoa | `#bs.soan/<mã>` | Bấm Gửi trưởng khoa ở cuối trang khi chưa đủ điều kiện: lỗi hiện ở đầu form, ngoài vùng nhìn, nên trông như nút không chạy. Hai lỗi in dính liền: “…giai đoạn 'Thực hiện'Bước S001 còn là đề xuất AI chưa xử lý” | Lỗi hiện cạnh nút hoặc trang cuộn tới chỗ lỗi; mỗi lỗi một dòng |
| G42 | Trung bình | Cải tiến | Đánh dấu quy trình gửi lại ở mọi cấp duyệt | #tk.duyet, #hd.td, #gd.qd | Gửi lại sau khi hội đồng từ chối: trưởng khoa và hội đồng thấy như quy trình mới, không có lý do lần trước, phiên bản vẫn là v1. Hội đồng vừa từ chối 1 phút trước cũng không thấy dấu vết | Như G24, áp dụng cho mọi cấp: ghi “Gửi lại lần n”, cấp và lý do trả lại lần trước |
| G43 | Thấp | Cải tiến | Hộp Từ chối ghi rõ quy trình và nơi quy trình quay về | #tk.duyet, #hd.td, #gd.qd | Hộp “Từ chối quy trình” không ghi mã hay tên dịch vụ. Không cho biết quy trình sẽ về Nháp của người soạn và phải duyệt lại từ cấp trưởng khoa | Hộp ghi tên dịch vụ, khoa, phiên bản và câu “Quy trình trả về người soạn, duyệt lại từ trưởng khoa”. Làm cùng G36 |
| C6 | Thấp | Cải tiến | Hộp xác nhận cho Ban hành và Thu hồi | #gd.qd | Đã thử: Ban hành có hộp thoại nhập số quyết định và ngày hiệu lực; Thu hồi có hộp thoại lý do bắt buộc. Còn thiếu tên quy trình trong hộp (G36) | Giữ hai hộp thoại này; dùng cùng mẫu cho các nút còn chạy ngay (G2, G14, G21, G32, G33) |

### Gói 2B — Định mức và bấm giờ (7 việc)

| Mã | Mức | Loại | Việc cần làm | Màn hình | Hiện tượng | Kết quả mong muốn |
| :-: | :-: | :-- | :-- | :-- | :-- | :-- |
| L9 | Trung bình | Lỗi | Định mức xét nghiệm không hiện đơn giá | #xn.dm/DM-AB-XN-GLU-…-MUA-v1 | Hóa chất, vật tư, máy hiện “—” ở cột giá; “Tổng chi phí tạm tính: 1.970 đ” chỉ gồm nhân công | Hiện đơn giá và thành tiền từng dòng; tổng gồm đủ các nhóm, hoặc ghi rõ dòng nào thiếu giá |
| L12 | Thấp | Lỗi | Dòng nhân lực trống trong phiếu bấm giờ | #dd.phieu/BG-…-0051 | Bước S003 có dòng “· 0 người · 0,00 phút”. Gặp lại ở bước S005 của phiếu BG-THU-N51-B-K01-0116 | Không hiện dòng trống; bước chưa khai nhân lực thì ghi rõ “Chưa khai nhân lực” |
| G17 | Thấp | Lỗi | Dấu thập phân không thống nhất | #dd.phieu | “Phút đo được” hiện 0.13; nơi khác dùng dấu phẩy | Dùng dấu phẩy thống nhất: 0,13 |
| G34 | Trung bình | Lỗi | Cho xác nhận và khóa bộ định mức chưa có đơn giá | #tk.dm/DM-THU-N51-B-K01-v2 | Cả 3 dòng có Đơn giá “—”, Tổng chi phí tạm tính 0 đ, bước S005 không có nguồn lực; vẫn xác nhận và khóa được, không cảnh báo | Cảnh báo dòng thiếu đơn giá và bước chưa có nguồn lực trước khi xác nhận và khóa |
| C4 | Trung bình | Cải tiến | Ghi đơn vị của đơn giá | #tk.dm | “5 phút × 63.381 đ = 5.282 đ” và “1 bộ × 950.000 đ = 2.375 đ” trông như tính sai | Ghi “63.381 đ/giờ” và “950.000 đ ÷ số lần dùng” |
| C5 | Trung bình | Cải tiến | Xác nhận nhiều dòng định mức một lần | #tk.dm | Trưởng khoa phải bấm 13 lần cho 13 dòng | Chọn nhiều và “Xác nhận tất cả”; đổi câu báo thành “còn 13 dòng chưa xác nhận” |
| C8 | Trung bình | Cải tiến | Phiếu bấm giờ dùng được trên máy tính bảng | #dd.phieu | “Bấm giờ” và “Ghi ca” trông như chữ thường, ô nhập nhỏ, đồng hồ chèn sát ô nhập, chức danh phải tự gõ | Nút to, chức danh chọn sẵn, chuyển bước bằng một chạm, có danh sách ca đã ghi để sửa. Làm cùng G15 |

### Gói 2C — Tính giá, giải trình, phương án giá (10 việc)

| Mã | Mức | Loại | Việc cần làm | Màn hình | Hiện tượng | Kết quả mong muốn |
| :-: | :-: | :-- | :-- | :-- | :-- | :-- |
| L11 | Trung bình | Lỗi | Màn Tính giá: dấu chấm thừa, URL không đổi, link sâu không mở | #tc.tg.kq | Danh sách lần tính có dấu chấm đầu dòng thừa; chọn lần tính thì URL không đổi; #tc.tg.kq/TG-2026-020 không mở đúng lần tính | Bỏ dấu chấm; URL đổi theo lần tính đang chọn; link sâu mở đúng lần tính |
| G18 | Trung bình | Cải tiến | Màn Tính giá: kết quả và thông báo nằm ngoài tầm nhìn | #tc.tg.kq | Danh sách lần tính dài. Chọn lần tính ở cuối thì kết quả hiện ở đầu trang; thanh nút ở cuối trang; kết quả “Kiểm ảnh chụp” lại hiện ở đầu trang | Danh sách cuộn riêng, kết quả luôn nằm cạnh; thông báo hiện gần nút vừa bấm |
| G19 | Trung bình | Cải tiến | Nút “Kiểm ảnh chụp” bật khi chưa có ảnh chụp | #tc.tg.kq | Lần tính chưa khóa vẫn bấm được, trả về “Lần tính giá chưa khóa, chưa có ảnh chụp” | Làm mờ nút khi chưa khóa; đổi tên dễ hiểu, ví dụ “Kiểm tra số liệu đã khóa” |
| G20 | Trung bình | Cải tiến | Danh sách lần tính không phân biệt được bản trùng tên | #tc.tg.kq | Có 3 dòng cùng tên “Kịch bản của An Bình - Tính giá KCB BHYT 2026 (không khấu hao, không tích lũy)”; danh sách không hiện mã, ngày tạo, người tạo. Nhân bản tự đặt tên “(bản sao)” | Hiện mã lần tính, ngày tạo, người tạo; cho đặt tên khi nhân bản |
| G25 | Thấp | Cải tiến | Một số màn tải chậm | #tk.pa, Kế hoạch chất lượng, Số liệu kế toán, Phương án giá | Tải 2 đến 3 giây, chỉ hiện “Đang tải…” | Tải dưới 1 giây, hoặc hiện khung chờ có bố cục |
| G44 | Trung bình | Lỗi | “Phương án giá chờ quyết định” chỉ hiện phương án đang chờ | #gd.pa, #tk.pa | Liên kết “Phương án giá chờ quyết định” mở danh sách mọi phương án: “Đã duyệt”, “Đã được cấp thẩm quyền duyệt” lẫn với “Chờ phê duyệt”, không lọc và không xếp theo trạng thái | Mặc định chỉ hiện “Chờ phê duyệt”; có bộ lọc trạng thái |
| G45 | Trung bình | Cải tiến | Màn hình duyệt phương án giá đủ thông tin để quyết định | #gd.pa/PAG-2026-112 | Bảng chỉ có Giá thành, Giá tính, Giá đề xuất, không có cột chênh lệch. Nhãn “Cần căn cứ” không bấm được, không rõ căn cứ nhập ở đâu. Thanh dưới ghi “Bước tiếp theo của phương án này.” mà không nói bước gì. Trên /nc, Tài chính không có nút tạo phương án giá | Thêm cột chênh lệch so với giá thành (đ và %); “Cần căn cứ” mở chỗ xem hoặc nhập căn cứ; thanh dưới ghi rõ việc cần làm; có nút tạo phương án trên /nc |
| T11 | Trung bình | Cải tiến | Hiện lý do của nhãn “Cảnh báo” ở kết quả tính giá | #tc.tg.kq | Cả 6 dịch vụ của lần tính An Bình đều “Cảnh báo”, không ghi vì sao | Bấm vào nhãn thấy danh sách cảnh báo của dịch vụ đó |
| C9 | Trung bình | Cải tiến | Trang “Hôm nay” theo đúng vai | #tc.nay | Tài chính kế toán đang thấy việc của Giám đốc; dòng việc không bấm vào được | Hiện việc đúng vai; bấm vào mở đúng màn hình |
| C11 | Trung bình | Cải tiến | Bàn so sánh giá dễ nhìn hơn | #tc.gia.ss | Cột Nhận xét chỉ là thanh màu; khi “0 cơ sở” không nêu lý do | Thanh thấp nhất, trung vị, cao nhất có đánh dấu giá của viện; nhận xét bằng chữ; nêu lý do khi chưa đủ dữ liệu |

### Gói 2D — Toàn bộ /nc (11 việc)

| Mã | Mức | Loại | Việc cần làm | Màn hình | Hiện tượng | Kết quả mong muốn |
| :-: | :-: | :-- | :-- | :-- | :-- | :-- |
| C1 | Cao | Cải tiến | Hiện tên trước, mã để phụ | Toàn bộ /nc | Tiêu đề quy trình là QT-3.54-AB-CDHA-v1; danh sách định mức, phiếu bấm giờ, giải trình, khoa chỉ có mã | Tên dịch vụ và tên khoa đứng trước, mã nhỏ bên cạnh |
| C2 | Cao | Cải tiến | Thay ô gõ mã bằng ô chọn có tìm kiếm | So sánh phiên bản, Lập phiếu bấm giờ, Kết quả bấm giờ, So hai lần tính, Đối soát, Nhật ký, Soạn mới | Phải gõ mã, ví dụ TG-2026-020, trong khi mã không hiện ở danh sách. Danh sách dịch vụ ở Soạn mới không tìm kiếm được | Ô chọn có tìm theo tên |
| C3 | Trung bình | Cải tiến | Dàn lại các form nhập | Soạn mới, Trình soạn, Lập phiếu, Xuất hồ sơ, các thanh lọc | Điều khiển mặc định, nhãn dính liền ô, ô nhập rộng khoảng 150 px | Form dàn theo lưới, nhãn rõ, ô đủ rộng. Làm cùng G7 |
| C7 | Trung bình | Cải tiến | Thanh tiến độ ba chặng cho từng dịch vụ | #bs.viec, #gd.tq | Cột “Tình trạng chuỗi” hiện “Chưa có quy trình” cạnh trạng thái “Nháp” | Thanh quy trình → định mức → giá cho từng dịch vụ; tổng quan toàn viện dạng phễu theo khoa |
| C10 | Trung bình | Cải tiến | Danh sách có lọc, sắp xếp, phân trang | Các danh sách | Chưa có; chưa mặc định theo khoa của người dùng | Lọc, sắp xếp, phân trang, mặc định theo khoa. Làm cùng L2, G16, G20 |
| C12 | Trung bình | Cải tiến | Bỏ từ kỹ thuật khỏi giao diện | Toàn bộ /nc | “server”, “Desk”, “SCR-DSK”, #bs.viec, “Kiểm ảnh chụp”, “Phương sai”, tên vai tiếng Anh | Dùng từ nghiệp vụ tiếng Việt; “Phương sai” đổi thành “Chênh lệch” |
| C13 | Thấp | Cải tiến | Gọn màn hình chọn vai | #chon | Thẻ trùng tên: Tài chính kế toán 3 thẻ, Giám đốc 2 thẻ, Kỹ thuật viên trưởng 2 thẻ; hiện mọi vai | Gộp thẻ trùng; chỉ hiện vai người dùng có |
| L10 | Trung bình | Lỗi | Tên tham số là mã tiếng Anh | #qt.ts | Hiện min_time_study_cases, price_valid_months, benchmark_window_months… | Tên và mô tả tiếng Việt, kèm đơn vị. Trang Tham số vận hành trên Desk đã có nhãn tiếng Việt, dùng lại; bỏ mã FR-ADM-003 khỏi dòng chú thích |
| G23 | Trung bình | Cải tiến | Màn hình hẹp (điện thoại) không dùng được | #tk.dm, #tc.gia.ss, #gd.tq | Ở chiều ngang 500 px: menu xuống 2 đến 3 dòng; bảng định mức tràn ngang, cột Thành tiền và nút Xác nhận dòng bị cắt; Bàn so sánh giá tràn ngang; bộ lọc khoa ở Toàn viện là 16 nút chiếm gần hết màn hình | Menu thu gọn; bảng chuyển dạng thẻ hoặc cuộn ngang có cố định cột đầu; bộ lọc khoa là ô chọn |
| G47 | Thấp | Lỗi | Tắt thông báo nổi khi chuyển màn hình | Toàn bộ /nc | Thông báo “Đã gửi trưởng khoa”, “Đã từ chối: …” còn hiện sau khi sang màn hình hoặc quy trình khác, dễ hiểu nhầm là của bản ghi đang mở | Tắt khi đổi màn hình; thông báo luôn ghi mã bản ghi |
| T12 | Thấp | Cải tiến | Bổ sung cột còn thiếu ở các danh mục | Mặt hàng và đơn giá; Thiết bị và phòng; Danh mục kỹ thuật; Định mức một kết quả | Thiếu cột đơn giá; thiếu mã dịch vụ và cột Chuyên khoa hiện số 28, 3, 24; thiếu hệ số k của xét nghiệm | Thêm các cột này; Chuyên khoa hiện tên |

### Gói 2E — Trình soạn Desk và trình soạn AI (5 việc)

| Mã | Mức | Loại | Việc cần làm | Màn hình | Hiện tượng | Kết quả mong muốn |
| :-: | :-: | :-- | :-- | :-- | :-- | :-- |
| G27 | Trung bình | Lỗi | Tìm kiếm của Desk không tìm thấy quy trình | Desk: ô Tìm | Gõ QT-THU-F002-B-K01-v1 trả “Không tìm thấy kết quả nào”; bộ lọc là danh mục ERP (Khách hàng, Nhà cung cấp, Mục, Hóa đơn) | Tìm được quy trình, dịch vụ, bộ định mức theo mã và tên; bỏ danh mục không liên quan |
| G28 | Thấp | Lỗi | Menu “Thao tác khác” không tự đóng | Desk: trình soạn quy trình | Mở menu rồi bấm chỗ khác, menu vẫn mở và đè lên nội dung, kể cả khi chuyển sang quy trình khác | Menu đóng khi bấm ra ngoài hoặc chuyển trang |
| G29 | Trung bình | Cải tiến | Form “Tạo quy trình” gõ mã tự do, bỏ qua bước Yêu cầu và AI | Desk: trình soạn, menu Thao tác khác | Hai ô Dịch vụ kỹ thuật và Khoa phải gõ mã, không gợi ý; tạo xong vào thẳng bước Soạn. Nút “Soạn quy trình mới” ở danh sách thì có ô chọn tìm kiếm và trình hướng dẫn AI | Chỉ giữ một đường tạo quy trình, dùng ô chọn có tìm kiếm |
| G30 | Thấp | Cải tiến | Ô chọn có mục tạo danh mục mới | Desk: trình hướng dẫn soạn quy trình | Ô chọn dịch vụ và khoa có mục “Tạo Dịch vụ kỹ thuật”, “Tạo Khoa phòng”, “Tìm Kiếm Nâng Cao” | Ẩn các mục này với người soạn |
| G49 | Trung bình | Lỗi | Bước Nguồn của trình soạn AI hiện thông tin thống nhất | Desk › Soạn quy trình mới, bước 1 | Với dịch vụ 28.10: khung trên ghi quy trình 10 của 2633/QĐ-BYT “đã chọn làm nguồn”, ngay dưới ghi “0 mục hướng dẫn đã xác nhận, còn hiệu lực” và một bảng trống | Một danh sách nguồn duy nhất, ghi rõ nguồn nào sẽ được dùng; ẩn bảng khi trống |

## Đợt 3

### Gói 3A — Soạn quy trình trên /nc (5 việc)

| Mã | Mức | Loại | Việc cần làm | Màn hình | Hiện tượng | Kết quả mong muốn |
| :-: | :-: | :-- | :-- | :-- | :-- | :-- |
| T15 | Cao | Chức năng mới | Hợp nhất /nc với trình soạn Desk | /nc và /desk/procedure-hub | Có hai giao diện song song. Trình soạn Desk đã có: thanh 5 bước, các cấp duyệt, kiểm tra trước khi gửi, sửa và sắp lại bước, thêm nguồn lực, trích dẫn, AI soạn dự thảo, lọc theo trạng thái, tên đứng trước mã, In PDF và DOCX. /nc thiếu hầu hết | Chọn một giao diện chính cho bệnh viện; đưa các thành phần đã có của trình soạn Desk vào /nc thay vì làm mới. Giải quyết luôn T1, T2, T7, C1, C7, C10 |
| T1 | Cao | Chức năng mới | Đưa “Nhờ AI soạn dự thảo” lên /nc | #bs.soan | Trình soạn Desk đã có trình hướng dẫn 3 bước Nguồn, Yêu cầu, Soạn và chạy được (đã thử với THU-N34-GLU). /nc chưa có, và không có đường dẫn sang | Mở được trình hướng dẫn này ngay từ /nc; bản dự thảo AI xem và sửa tại chỗ. Làm cùng T15 |
| T2 | Cao | Chức năng mới | Sửa bước và gán nguồn lực cho bước trên /nc | #bs.soan | Trên /nc chỉ thêm và xóa được bước; gán nhân lực, vật tư, thiết bị cho bước phải sang Desk | Sửa bước và gán nguồn lực theo bước ngay trên /nc. Làm cùng G4 |
| G40 | Trung bình | Chức năng mới | Cho xử lý đề xuất của AI ngay trên /nc | #bs.soan/QT-THU-N34-GLU-K01-v1 | Bản nháp do AI tạo bị chặn gửi vì “Bước S001 còn là đề xuất AI chưa xử lý”, nhưng /nc không có nút Chấp nhận hay Bỏ đề xuất, chỉ có Xóa bước. Phải sang Desk mới gửi được | Mỗi bước do AI đề xuất có nút Chấp nhận, Sửa, Bỏ trên /nc. Làm cùng T15 |
| T7 | Trung bình | Chức năng mới | Phiên bản mới, sao chép, tải PDF và DOCX quy trình trên /nc | #bs.soan, #bs.ds | Chỉ có trên Desk | Có nút ngay trên trình soạn và danh sách quy trình |

### Gói 3B — Hội đồng (1 việc)

| Mã | Mức | Loại | Việc cần làm | Màn hình | Hiện tượng | Kết quả mong muốn |
| :-: | :-: | :-- | :-- | :-- | :-- | :-- |
| T3 | Cao | Chức năng mới | Ý kiến hội đồng theo từng bước trên /nc | #hd.td | Thẻ vai ghi “Ghi ý kiến theo bước, kết luận” nhưng việc này chỉ có trên Desk | Thành viên hội đồng ghi ý kiến theo bước và kết luận thẩm định trên /nc. Làm cùng G13 |

### Gói 3C — Định mức (1 việc)

| Mã | Mức | Loại | Việc cần làm | Màn hình | Hiện tượng | Kết quả mong muốn |
| :-: | :-: | :-- | :-- | :-- | :-- | :-- |
| T6 | Trung bình | Chức năng mới | Tạo và sửa bộ định mức trên /nc | #bs.dm, #tk.dm | Tạo bộ định mức, thêm bớt dòng, sửa hao hụt chỉ có trên Desk | Làm được ngay trên /nc |

### Gói 3D — Tài chính kế toán (3 việc)

| Mã | Mức | Loại | Việc cần làm | Màn hình | Hiện tượng | Kết quả mong muốn |
| :-: | :-: | :-- | :-- | :-- | :-- | :-- |
| T4 | Trung bình | Chức năng mới | Nạp và chốt số liệu kế toán, sản lượng trên /nc | #tc.dv.ts | Nạp, ánh xạ, chốt số liệu kế toán và sản lượng chỉ có trên Desk | Nạp tệp Excel, xem lỗi ánh xạ và chốt số liệu trên /nc |
| T5 | Trung bình | Chức năng mới | Gợi ý và kịch bản điều chỉnh giá trên /nc | #tc.gia.ss | Gợi ý điều chỉnh, kịch bản, phân tích độ nhạy chỉ có trên Desk | Xem gợi ý, tạo và so sánh kịch bản trên /nc |
| T10 | Trung bình | Chức năng mới | Phương án giá: giá hiện hành, phần trăm thay đổi, tác động doanh thu | #tc.gia.pa | Chưa có ba thông tin này | Thêm cột giá hiện hành, phần trăm thay đổi và tác động doanh thu |

### Gói 3E — Thông báo và việc cần làm (2 việc)

| Mã | Mức | Loại | Việc cần làm | Màn hình | Hiện tượng | Kết quả mong muốn |
| :-: | :-: | :-- | :-- | :-- | :-- | :-- |
| T9 | Trung bình | Chức năng mới | Thông báo, việc cần làm, tìm kiếm chung, trợ giúp | /nc | Chưa có thông báo và hộp việc cần làm theo người dùng, chưa có tìm kiếm chung và trợ giúp trong màn hình | Chuông thông báo và danh sách việc theo người dùng; ô tìm kiếm; trợ giúp theo màn hình. Làm cùng G11 |
| G11 | Trung bình | Cải tiến | Không có thông báo cho người soạn | /nc | Quy trình bị từ chối nhưng người soạn không nhận được thông báo nào trên /nc | Có thông báo trong /nc khi quy trình được duyệt hoặc bị từ chối |

### Gói 3F — Các vai còn lại (1 việc)

| Mã | Mức | Loại | Việc cần làm | Màn hình | Hiện tượng | Kết quả mong muốn |
| :-: | :-: | :-- | :-- | :-- | :-- | :-- |
| T14 | Thấp | Chức năng mới | Các việc còn lại chỉ có trên Desk | Kỹ thuật viên trưởng, Quản lý nguồn lực, Quản lý văn bản, Quản trị | Sửa hệ thống xét nghiệm, kế hoạch chất lượng, ngoại kiểm; mặt hàng, đơn giá, thiết bị, hồ sơ tuân thủ; văn bản, thay thế, ánh xạ; người dùng, quyền, mẫu định mức | Lên kế hoạch đưa dần lên /nc sau T1 đến T7 |

## Đợt 4

### Gói 4A — Kiểm tra (6 việc)

| Mã | Mức | Loại | Việc cần làm | Màn hình | Hiện tượng | Kết quả mong muốn |
| :-: | :-: | :-- | :-- | :-- | :-- | :-- |
| K1 | Trung bình | Cần kiểm tra | Thư viện văn bản: 4 quyết định “Tập 2” hiện “Chưa hiệu lực” | #vb.tv | Các quyết định 2643, 3074, 2532, 3376/QĐ-BYT hiện “Chưa hiệu lực” | Kiểm tra ngày hiệu lực và cách tính trạng thái |
| G16 | Thấp | Cần kiểm tra | Số phiếu bấm giờ nhảy từ 0051 lên 0116 | #dd.phieu | Danh sách hiện đủ 7 phiếu, gồm cả phiếu vừa lập, nhưng số phiếu nhảy từ 0051 lên 0116. Nhiều khả năng do phiếu thử đã xóa | Xác nhận lý do nhảy số; nếu không phải do xóa thì kiểm tra danh sách có thiếu phiếu không |
| G22 | Trung bình | Cần kiểm tra | “Dữ liệu còn thiếu” không chọn được lần tính | #tc.tg.thieu, #tv.thieu | Luôn hiện “Không có dữ liệu”; không có ô chọn lần tính, chỉ có liên kết “Mở báo cáo trên Desk”. Trong khi có lần tính tên “GV Biến thể V4 - thiếu đơn giá THUOCX” | Chọn lần tính và hiện dữ liệu còn thiếu của lần đó |
| G31 | Thấp | Cần kiểm tra | Dự thảo AI cho dịch vụ xét nghiệm ra bước lâm sàng chung | Desk: trình hướng dẫn AI | Với THU-N34-GLU (không có văn bản của Bộ) AI tạo khung và 1 bước “Kết thúc quy trình” có nội dung bàn giao người bệnh, không có bước Thực hiện | Khung theo mẫu xét nghiệm khi dịch vụ là xét nghiệm; có sẵn bước Thực hiện để không bị chặn gửi |
| G46 | Thấp | Cần kiểm tra | Nhập dữ liệu từ Excel: cho chọn danh mục cần nhập | Desk › Nhập dữ liệu từ Excel | Mở từ menu thì trang ghi cố định “Danh mục: Chức danh”, không có ô chọn danh mục khác. Danh sách Dịch vụ kỹ thuật có nút “Nhập từ Excel” riêng. Chưa chạy thử được vì trình duyệt thử không tải tệp lên được | Có ô chọn danh mục trên trang, tệp mẫu theo danh mục đã chọn. Cần người thử nạp một tệp thật |
| G50 | Trung bình | Cần kiểm tra | Đối chiếu dự thảo AI với văn bản gốc | #bs.soan/QT-28.10-K01-v1 | Mục “2.2. Thiết bị y tế” gồm cả thuốc nhuộm, cồn, găng tay, khẩu trang. Phần Chuẩn bị ghi cồn 70% và 90%, bước thực hiện ghi cồn 96°. Mục 5 và mục 6 của hướng dẫn gộp vào một phần, tiêu đề mục 6 nằm giữa nội dung | Người có chuyên môn đối chiếu với 2633/QĐ-BYT quy trình 10; nếu sai do trích thì sửa cách tách mục |

### Gói 4B — Dọn dữ liệu kiểm thử (2 việc)

| Mã | Mức | Loại | Việc cần làm | Màn hình | Hiện tượng | Kết quả mong muốn |
| :-: | :-: | :-- | :-- | :-- | :-- | :-- |
| D1 | Thấp | Dọn dữ liệu | Xóa dữ liệu kiểm thử ngày 29/12/2026 | Desk | Bản ghi tạo hoặc đổi trạng thái khi rà soát: quy trình QT-THU-F002-B-K01-v1 (đã ban hành với số quyết định thử KIEMTHU-01/QD-2026 rồi thu hồi), QT-THU-N51-A-K01-v1 (Nháp, 1 bước thử, đã bị hội đồng và giám đốc từ chối thử), QT-THU-N34-GLU-K01-v1 (Nháp, khung do AI tạo), QT-28.10-K01-v1 (Nháp, dự thảo AI từ 2633/QĐ-BYT, tại Khoa K01); phiếu bấm giờ BG-THU-N51-B-K01-0116 (chưa có ca); lần tính “Tính giá THU-N51-A 2026 (bản sao)” (Đã khóa, kết quả SC-00051); bộ định mức DM-THU-N51-B-K01-v2 (có sẵn, đã được xác nhận và khóa khi thử) | Xóa hoặc đánh dấu là dữ liệu kiểm thử |
| C14 | Thấp | Dọn dữ liệu | Dọn dữ liệu kiểm thử trước khi trình diễn | Dữ liệu | Có dữ liệu Smoke, THU, GV và các tên thử như “viêm da”, “mua bán trao đỏi” | Tách môi trường trình diễn, hoặc xóa dữ liệu thử |

## Ngoài phiếu

### Đã giao ở phiếu khác (1 việc)

| Mã | Mức | Loại | Việc cần làm | Màn hình | Hiện tượng | Kết quả mong muốn |
| :-: | :-: | :-- | :-- | :-- | :-- | :-- |
| T13 | Trung bình | Chức năng mới | Nhóm tự chủ theo Nghị định 192/2026 | Bộ tham số tính giá | Chưa có lựa chọn nhóm tự chủ (yêu cầu mới ngày 28/12) | Theo tài liệu yêu cầu cập nhật Nghị định 192 trong dự án |
