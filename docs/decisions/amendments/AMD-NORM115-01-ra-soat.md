# Rà soát giao diện người dùng NormCore (/nc) — đề xuất cho đội phát triển

> Ngày rà soát: 29/12/2026 · Địa chỉ: `https://asset.miyano.com.vn/nc` · Tài khoản: Administrator (có đủ 10 vai trò NC)
> Cách làm: mở lần lượt 53 màn hình của 12 vai, đọc số liệu, thử các thao tác chỉ xem (lọc, chọn lần tính, so sánh). Lần 1 chỉ xem. Lần 2 (13:33 cùng ngày) thử luồng ghi trên dịch vụ kiểm thử THU-F002-B, kết quả ở mục 7. Lần 3 (13:42–13:53) rà soát bổ sung trên dữ liệu kiểm thử THU, kết quả ở mục 7.4. Các lần sau (14:05–14:43) thử nốt các luồng còn lại, có dùng Desk, kết quả ở mục 7.6–7.8.
> Danh sách task cho đội phát triển (93 dòng: lỗi L1–L12, G1–G50, K1; dọn dữ liệu D1; chức năng còn thiếu T1–T15; cải tiến dễ dùng C1–C14): https://claude.ai/artifact/8uUp6cNue6bqsKzXAN5zQJ

## 1. Kết luận nhanh

- **Chuỗi nghiệp vụ chạy thông và số liệu khớp.** Quy trình → định mức → giá thành → so sánh → phương án giá → hồ sơ Phụ lục II–V đều có màn hình. Các phép cộng đã kiểm lại đều đúng (bộ định mức Thay băng 68.473 đ; lệch so với trung vị 46,08%; cửa sổ 24 tháng loại đúng giá tham chiếu tháng 8/2024).
- **/nc mới là lớp xem.** 34/53 màn hình phải chuyển sang Desk để làm việc chính, kể cả nhờ AI soạn quy trình, sửa bước, ý kiến hội đồng, nạp số liệu, điều chỉnh giá.
- **Nhân viên y tế khó dùng vì ba lý do:** hiện mã thay cho tên, bắt gõ mã vào ô trống, và form nhập chưa được dàn trang.
- **Có 12 lỗi hiển thị hoặc logic** cần sửa trước khi đưa cho bệnh viện (mục 2), cộng 50 vấn đề thấy khi thử thao tác thật (mục 7).

## 2. Lỗi đã thấy

| # | Màn hình | Hiện tượng | Đề xuất | Mức |
| :-: | :-- | :-- | :-- | :-: |
| L1 | So sánh phiên bản `#tk.ss` | Dòng tóm tắt in nguyên JSON: `{ "added": 0, "removed": 0, "changed": 0 } phần, … bước, … nguồn lực` | In số: "0 phần, 0 bước, 0 nguồn lực thay đổi" | Cao |
| L2 | Nhật ký `#ks.nk` | Không lọc: dòng mới nhất là 30/11/2026 20:11. Lọc từ 01/12/2026: có sự kiện đến 29/12/2026. Danh sách mặc định bị cắt và không hiện sự kiện mới nhất | Sắp xếp mới nhất trước, thêm phân trang và tổng số dòng | Cao |
| L3 | Trình soạn `#bs.soan/<mã>` | Phần văn bản hiện nguyên thẻ HTML: `<p>Quy trình demo BV An Bình.</p>` | Hiển thị nội dung đã định dạng. Chỉ gặp ở nội dung nhập từ Desk; nội dung nhập trên /nc hiện đúng | Cao |
| L4 | Phương án giá `#tc.gia.pa/PAG-2026-106` | Làm tròn xuống 100 đ sinh cờ "Dưới giá thành" ở 3/6 dịch vụ (91.942 → 91.900; 46.329 → 46.300; 29.244 → 29.200) | Làm tròn lên, hoặc không coi chênh lệch do làm tròn là dưới giá thành | Cao |
| L5 | Tổng quan `#gd.tq`, `#tc.nay` | "Đã duyệt giá: 0" trong khi có 4 phương án "Đã duyệt" và 1 "Đã được cấp thẩm quyền duyệt" | Kiểm tra cách tính chỉ số chuỗi | Cao |
| L6 | Bảng giải trình `#tk.gt/SC-00048` | (a) Bảng Phân bổ hiện mã tiếng Anh: LABOR, DRUG_SUPPLY, UTILITY, MANAGEMENT, LABOR_MIN, DIRECT_COST, VOLUME. (b) "Chi phí trực tiếp theo bước" không chia theo bước. (c) "Cơ cấu giá thành" chỉ cộng 38,9%, thiếu phần phân bổ 72.321 đ | Dịch nhãn; thêm cột bước; đưa phần phân bổ vào cơ cấu cho đủ 100% | Cao |
| L7 | Soạn mới `#bs.moi/<mã dịch vụ>` | Đã chọn sẵn dịch vụ vẫn báo "Còn thiếu: dịch vụ và khoa" | Thông báo theo đúng ô còn trống; tự điền khoa của người dùng | TB |
| L8 | Trình soạn `#bs.soan` (chưa chọn) | Hiện "Quy trình không còn sửa được" và nút Gửi trưởng khoa | Ẩn thanh thao tác khi chưa chọn quy trình | TB |
| L9 | Định mức xét nghiệm `#xn.dm/DM-AB-XN-GLU-…-MUA-v1` | Hóa chất, vật tư, máy đều "—" ở đơn giá; "Tổng chi phí tạm tính: 1.970 đ" chỉ gồm nhân công | Hiện đơn giá, hoặc bỏ tổng tạm tính và ghi rõ giá tính ở lần tính giá | TB |
| L10 | Tham số vận hành `#qt.ts` | Tên tham số là mã tiếng Anh: `min_time_study_cases`, `price_valid_months`, `benchmark_window_months`… | Dịch nhãn sang tiếng Việt | TB |
| L11 | Tính giá `#tc.tg.kq` | Danh sách lần tính có dấu chấm đầu dòng thừa; chọn lần tính không đổi địa chỉ; `#tc.tg.kq/TG-2026-020` không mở đúng lần tính như các màn hình khác | Bỏ dấu chấm; hỗ trợ địa chỉ theo mã | TB |
| L12 | Phiếu bấm giờ `#dd.phieu/BG-…-0051` | Bước S003 có dòng rỗng "· 0 người · 0,00 phút" | Bỏ dòng định mức không có chức danh | Thấp |

Cần đội phát triển kiểm tra thêm:

- **Hội đồng chuyên môn `#hd.td`.** Thẻ vai ghi "Hội đồng chuyên môn" nhưng màn hình là "Thư ký hội đồng". Hàng đợi trống với người có vai NC Council Member, trong khi 6 quy trình đang "Chờ hội đồng thẩm định" (5 ở lần rà soát 1, thêm 1 bản ghi kiểm thử ở lần 3). Thành viên hội đồng hiện không có danh sách việc trên /nc. Đã ghi thành G13.
- **Thư viện văn bản `#vb.tv`.** Bốn quyết định "Tập 2" ban hành 2025 – 02/2026 (2643, 3074, 2532, 3376/QĐ-BYT) hiện "Chưa hiệu lực".
- **Tốc độ.** Kế hoạch chất lượng, Số liệu kế toán, Phương án giá tải 2–3 giây, chậm hơn các màn hình khác.

## 3. Chức năng còn thiếu trên /nc

### 3.1 Phải sang Desk mới làm được

| Vai | Việc chỉ có trên Desk |
| :-- | :-- |
| Bác sĩ soạn | Nhờ AI soạn dự thảo, gợi ý AI, kiểm nhất quán, trích dẫn nguồn; sửa bước và gán nguồn lực cho bước; tạo phiên bản mới, sao chép, tải PDF/DOCX; tạo bộ định mức, thêm bớt dòng, sửa hao hụt |
| Hội đồng | Ghi ý kiến theo bước |
| Kỹ thuật viên trưởng | Sửa hệ thống xét nghiệm, kế hoạch chất lượng, ngoại kiểm; gợi ý định mức AI |
| Tài chính kế toán | Bộ tham số; nạp, ánh xạ, chốt số liệu kế toán; sản lượng; phân tích độ nhạy; gợi ý và kịch bản điều chỉnh giá; ghi kết quả cơ quan thẩm quyền; xác nhận giá tham chiếu, trích bảng giá PDF |
| Quản lý nguồn lực | Thêm, sửa mặt hàng, đơn giá, thiết bị, phòng, hồ sơ tuân thủ |
| Quản lý văn bản | Thêm văn bản, khai báo thay thế, xác nhận ánh xạ, gán khoa cho dịch vụ |
| Quản trị | Người dùng, ma trận quyền, mẫu định mức, thử kết nối AI, tham số vận hành |

Ưu tiên đưa lên /nc trước: **nhờ AI soạn dự thảo, sửa bước và nguồn lực, ý kiến hội đồng theo bước, nạp số liệu, gợi ý điều chỉnh giá.** Đây là các điểm đã nêu trong tài liệu giới thiệu sản phẩm.

### 3.2 Không có đường vào từ menu

Mười màn hình của Tài chính kế toán chỉ mở được qua "Bản đồ nghiệp vụ": Số liệu kế toán, Sản lượng và phân bổ, Cận lâm sàng và xuất kho, Dữ liệu còn thiếu, Thử giả định, So hai lần tính, Đối soát vật chất và sản lượng, Giá tham chiếu, Phương án giá, Xuất hồ sơ. Cần thêm thanh mục con dưới Đầu vào, Tính giá, Đối soát, So sánh và giá.

### 3.3 Chưa thấy

- Thông báo và hộp việc cần làm theo người dùng; tìm kiếm chung; trợ giúp trong màn hình.
- Hệ số k của xét nghiệm trên màn hình "Định mức một kết quả".
- Giá hiện hành, phần trăm thay đổi và tác động doanh thu ở phương án giá.
- Lựa chọn nhóm tự chủ theo Nghị định 192/2026 (yêu cầu mới ngày 28/12).
- Cột đơn giá ở "Mặt hàng và đơn giá" và "Thiết bị và phòng"; mã dịch vụ ở "Danh mục kỹ thuật" (cột Chuyên khoa đang hiện số 28, 3, 24).
- Lý do của nhãn "Cảnh báo" ở kết quả tính giá (cả 6 dịch vụ đều cảnh báo, không ghi vì sao).

## 4. Cải tiến để nhân viên y tế dễ dùng

1. **Hiện tên, mã để phụ.** Tiêu đề quy trình đang là `QT-3.54-AB-CDHA-v1`; danh sách định mức, phiếu bấm giờ, giải trình, khoa đều chỉ có mã. Đặt tên dịch vụ và tên khoa lên trước.
2. **Thay ô gõ mã bằng ô chọn có tìm kiếm.** Áp dụng cho So sánh phiên bản, Lập phiếu bấm giờ, Kết quả bấm giờ, So hai lần tính, hai màn hình Đối soát, Nhật ký. Mã lần tính (TG-2026-020) không hiện ở danh sách lần tính nhưng màn hình khác lại bắt gõ. Danh sách dịch vụ ở Soạn mới cần tìm kiếm vì danh mục thật có hàng nghìn kỹ thuật.
3. **Dàn lại các form.** Soạn mới, Trình soạn (ô nhập rộng khoảng 150 px), Lập phiếu, Xuất hồ sơ và các thanh lọc đang dùng điều khiển mặc định, nhãn dính liền ô.
4. **Ghi đơn vị của đơn giá.** Hiện "5 phút × 63.381 đ = 5.282 đ" và "1 bộ × 950.000 đ = 2.375 đ" trông như tính sai. Ghi "63.381 đ/giờ", "950.000 đ ÷ số lần dùng".
5. **Xác nhận định mức nhanh hơn.** Trưởng khoa phải bấm 13 lần cho 13 dòng. Thêm chọn nhiều và "Xác nhận tất cả"; đổi câu "chưa đủ điều kiện xác nhận" thành "còn 13 dòng chưa xác nhận".
6. **Hộp xác nhận cho thao tác không hoàn tác.** Ban hành, Từ chối, Thu hồi đang nằm ngay trên dòng danh sách. Cần hộp xác nhận kèm số quyết định và ngày hiệu lực (chưa bấm thử).
7. **Thanh tiến độ ba chặng** quy trình → định mức → giá cho từng dịch vụ, thay cột "Tình trạng chuỗi" (đang hiện "Chưa có quy trình" cạnh trạng thái "Nháp"). Tổng quan toàn viện nên là biểu đồ phễu theo khoa.
8. **Phiếu bấm giờ cho máy tính bảng.** Nút to, chức danh chọn sẵn từ định mức, đồng hồ chuyển bước bằng một chạm, có danh sách ca đã ghi để sửa.
9. **Trang "Hôm nay" theo đúng vai.** Tài chính đang thấy việc của Giám đốc. Mỗi dòng việc cần bấm vào được.
10. **Danh sách có lọc, sắp xếp, phân trang** và mặc định theo khoa của người dùng. Lần tính và lần nhập trùng tên cần thêm mã, ngày, người tạo.
11. **Bàn so sánh giá dễ nhìn hơn.** Vẽ thanh thấp nhất – trung vị – cao nhất có đánh dấu giá của viện; cột Nhận xét ghi bằng chữ; khi "0 cơ sở" thì nêu lý do (không có giá tham chiếu cùng loại giá).
12. **Bỏ từ kỹ thuật khỏi giao diện:** "server", "Desk", "SCR-DSK", `#bs.viec`, "Kiểm ảnh chụp", "Phương sai" (nên là "Chênh lệch"), tên vai tiếng Anh.
13. **Màn hình chọn vai.** Gộp các thẻ trùng tên (Tài chính kế toán ×3, Giám đốc ×2, Kỹ thuật viên trưởng ×2) và chỉ hiện vai người dùng có.
14. **Dọn dữ liệu kiểm thử** (Smoke…, THU…, GV…, "viêm da", "mua bán trao đỏi") trước khi trình diễn.

## 5. Chưa kiểm

- Thao tác ghi dữ liệu còn lại: nạp Excel (trình duyệt thử không tải tệp lên được); tạo bộ định mức mới trên Desk; bấm Phê duyệt hoặc Từ chối phương án giá (các phương án đang chờ là dữ liệu thử của người khác trên dữ liệu vàng GV và demo An Bình; tạo phương án mới chỉ có trên Desk). Ghi ca bấm giờ đã thử nhưng lỗi (G15). Các thao tác khác của chuỗi quy trình, định mức và tính giá đã thử ở mục 7, kể cả hội đồng thông qua, ban hành, thu hồi, xác nhận và khóa định mức (mục 7.7), từ chối ở hội đồng và giám đốc (mục 7.8).
- Không thử thao tác ghi trên dữ liệu demo An Bình và dữ liệu vàng GV, để không làm thay đổi số liệu đối chiếu. Riêng lần thử AI ở mục 7.8 tạo một bản nháp cho dịch vụ 28.10 tại Khoa K01, là khoa kiểm thử.
- Nội dung tệp xuất (Phụ lục II–V, PDF, Excel): trình duyệt thử không mở được tệp tải về, cần người mở tệp trên máy thật. AI soạn dự thảo đã thử (mục 7.6 và 7.8); gợi ý định mức và gợi ý điều chỉnh giá bằng AI chưa thử.
- Các màn hình trên Desk.
- Phân quyền thật theo từng vai: đăng nhập bằng Administrator nên chưa xác nhận được "mỗi người chỉ thấy phần việc của mình".
- Giao diện trên điện thoại: đã thử 6 màn hình ở chiều ngang 500 px (G23, mục 7.5), chưa thử trên máy thật.

## 6. Thứ tự làm đề xuất

1. Sửa các mục mức Cao: L1–L6, G1–G4, G9, G10, G13, G15, G21, G26, G32, G33, G35, G41, G48; thêm menu con cho Tài chính kế toán.
2. Hiện tên thay mã, thay ô gõ mã bằng ô chọn, dàn lại form.
3. Đưa lên /nc: AI soạn dự thảo, sửa bước và nguồn lực, ý kiến hội đồng, nạp số liệu, gợi ý điều chỉnh giá.
4. Phiếu bấm giờ cho máy tính bảng, trang "Hôm nay" theo vai, thông báo.
5. Các mục còn lại ở mục 3.3 và mục 4.

## 7. Thử luồng ghi dữ liệu: tạo nháp → thêm bước → gửi trưởng khoa

Thực hiện 13:33–13:35 ngày 29/12/2026 bằng vai Bác sĩ soạn, dịch vụ THU-F002-B, Khoa K01. Bản ghi tạo ra: `QT-THU-F002-B-K01-v1`. Sau các lần thử ở mục 7.3, 7.4 và 7.7, bản ghi đã đi hết chuỗi duyệt, được ban hành rồi thu hồi. Đây là dữ liệu kiểm thử, có thể xóa.

### 7.1 Kết quả

| Bước | Kết quả |
| :-- | :-- |
| Tạo bản nháp | Đạt. Tạo `QT-THU-F002-B-K01-v1`, chuyển thẳng vào trình soạn, ghi chú "Yêu cầu của bác sĩ" hiện ở khung Trạng thái |
| Lưu các phần | Đạt. Báo "Đã lưu các phần", nội dung giữ nguyên sau khi tải lại |
| Thêm bước | Đạt. Thêm 3 bước S001–S003, báo "Đã thêm bước" |
| Gửi trưởng khoa | Đạt. Trạng thái chuyển "Chờ trưởng khoa duyệt", màn hình chuyển sang chỉ đọc |
| Hàng đợi Trưởng khoa `#tk.duyet` | Đạt. Hiện ngay "1 quy trình chờ bạn quyết định" với Xem, Đồng ý, Từ chối |
| Nhật ký | Đạt một phần. Ghi 2 lần chuyển trạng thái (13:33 tạo nháp, 13:34 gửi duyệt) |

### 7.2 Vấn đề thấy thêm

| # | Hiện tượng | Đề xuất | Mức |
| :-: | :-- | :-- | :-: |
| G1 | Gửi trưởng khoa không kiểm tra nội dung: 5/7 phần văn bản còn trống và bước chưa có nguồn lực vẫn gửi được. /nc chỉ chặn khi chưa có bước ở giai đoạn Thực hiện hoặc còn đề xuất AI chưa xử lý (mục 7.8) | Chặn gửi khi thiếu phần bắt buộc, liệt kê phần còn thiếu | Cao |
| G2 | Gửi trưởng khoa chạy ngay sau một lần bấm, không hỏi lại; người soạn không có nút rút lại | Thêm hộp xác nhận và nút "Rút lại" khi trưởng khoa chưa xử lý | Cao |
| G3 | Nhật ký không ghi lần lưu nội dung và 3 lần thêm bước; chỉ có chuyển trạng thái | Ghi sự kiện sửa nội dung, thêm và xóa bước | Cao |
| G4 | Bước xếp theo thứ tự thêm, không theo giai đoạn: S001 Thực hiện đứng trước S002 Chuẩn bị. Trên /nc chỉ có Xóa, không sửa và không đổi thứ tự được | Cho sửa, kéo thả đổi thứ tự, hoặc tự xếp theo giai đoạn | Cao |
| G5 | Nút Thêm bước chỉ bật khi có cả Tên bước và Mô tả, nhưng không có dấu bắt buộc hay lời nhắc | Đánh dấu ô bắt buộc, hoặc cho để trống Mô tả | TB |
| G6 | Sau mỗi lần Lưu các phần hoặc Thêm bước, cả trang tải lại và nhảy về đầu; phải cuộn xuống để thêm bước tiếp | Cập nhật tại chỗ, giữ vị trí cuộn | TB |
| G7 | Ô Tên bước và Mô tả hẹp, chữ dài bị che | Dàn ô nhập rộng theo chiều ngang bảng | TB |
| G8 | Thông báo "Còn thiếu: dịch vụ và khoa" lặp lại với THU-F002-B đã chọn sẵn (xác nhận lỗi L7); chọn khoa xong thì thông báo đổi đúng | Như L7 | TB |

### 7.3 Thử vai Trưởng khoa: Từ chối

Thực hiện 13:40 ngày 29/12/2026 trên `QT-THU-F002-B-K01-v1`, từ hàng đợi `#tk.duyet`.

| Bước | Kết quả |
| :-- | :-- |
| Bấm Từ chối | Đạt. Mở hộp thoại "Từ chối quy trình", ô Lý do bắt buộc, nút Từ chối chỉ bật khi đã nhập lý do |
| Xác nhận từ chối | Đạt. Báo "Đã từ chối: QT-THU-F002-B-K01-v1", hàng đợi Trưởng khoa về trống |
| Quay về người soạn | Đạt. Quy trình về "Nháp", sửa được, giữ nguyên nội dung và 3 bước, nút Gửi trưởng khoa bật lại |
| Nhật ký | Đạt một phần. Ghi "Chờ trưởng khoa duyệt → Nháp" lúc 13:40 |

Hộp thoại từ chối là mẫu nên dùng lại cho Gửi trưởng khoa, Ban hành, Thu hồi.

| # | Hiện tượng | Đề xuất | Mức |
| :-: | :-- | :-- | :-: |
| G9 | Lý do từ chối không hiện ở trình soạn của người soạn. Trạng thái chỉ ghi "Nháp", không có dấu hiệu bị trả lại | Hiện khung "Trưởng khoa trả lại" kèm lý do, người trả, thời điểm ở đầu trình soạn; thêm nhãn "Bị trả lại" ở danh sách | Cao |
| G10 | Nhật ký không hiện lý do và không gọi tên sự kiện là từ chối; chỉ thấy một lần chuyển trạng thái | Thêm loại sự kiện "Từ chối" và cột ghi chú chứa lý do | Cao |
| G11 | Chưa thấy thông báo nào cho người soạn trên /nc sau khi bị từ chối | Thêm thông báo và mục "Bị trả lại" trong việc cần làm của người soạn | TB |
| G12 | Nút Xem ở hàng đợi Trưởng khoa mở màn hình của vai Bác sĩ soạn (`#bs.soan`), ở đó không có Đồng ý, Từ chối; phải quay lại hàng đợi | Mở bản xem của Trưởng khoa có sẵn hai nút quyết định | TB |

### 7.4 Rà soát bổ sung

Thực hiện 13:42–13:53 ngày 29/12/2026, chỉ trên bản ghi kiểm thử của mục 7 và dữ liệu kiểm thử THU.

| Việc thử | Kết quả |
| :-- | :-- |
| Gửi lại quy trình sau khi bị từ chối | Đạt. Trưởng khoa nhận lại ở `#tk.duyet`, nhưng không có dấu hiệu đây là lần gửi lại (G24) |
| Trưởng khoa bấm Đồng ý | Đạt. Báo "Đã đồng ý: QT-THU-F002-B-K01-v1", quy trình sang "Chờ hội đồng thẩm định". Chạy ngay, không hỏi lại (G14) |
| Hội đồng `#hd.td` | Không đạt. Hàng đợi trống dù 6 quy trình đang chờ (G13). Luồng dừng ở đây trên /nc với tài khoản Administrator |
| Lập phiếu bấm giờ | Đạt. Dịch vụ chưa có quy trình ban hành bị chặn đúng: "Dịch vụ chưa có quy trình đã ban hành tại khoa này." Với THU-N51-B, Khoa K01 tạo được `BG-THU-N51-B-K01-0116` |
| Bấm giờ | Đạt. Đồng hồ chạy, dừng và điền "Phút đo được" |
| Ghi ca | Không đạt. Báo lỗi chức danh (G15), chưa ghi được ca nào |
| Nhân bản lần tính | Đạt. Từ "Tính giá THU-N51-A 2026" tạo "Tính giá THU-N51-A 2026 (bản sao)", báo "Đã nhân bản" |
| Chạy tính giá trên bản sao | Đạt. Xong sau khoảng 1 giây: 1 dịch vụ "Thành công", giá thành 4.970 đ, giá tính 5.219 đ (bằng giá thành × 1,05), làm tròn 5.200 đ, giải trình `SC-00051` |
| Khóa lần tính trên bản sao | Đạt. Báo "Đã khóa lần tính", nút Khóa mờ đi. Không hỏi lại trước khi khóa (G21) |
| Kiểm ảnh chụp | Đạt trên lần đã khóa: "Ảnh chụp khớp: 1 dịch vụ, 1 dòng, không có khác biệt." Trên lần chưa khóa báo "Lần tính giá chưa khóa, chưa có ảnh chụp" (G19) |
| Dữ liệu còn thiếu `#tv.thieu` | Luôn hiện "Không có dữ liệu", không có ô chọn lần tính (G22) |
| Màn hình hẹp 500 px | Không đạt ở `#tk.dm/DM-AB-NGO-THAYBANG-AB-NGOAI-v2` (G23) |

| # | Hiện tượng | Đề xuất | Mức |
| :-: | :-- | :-- | :-: |
| G13 | Hàng đợi hội đồng `#hd.td` trống với tài khoản có vai Thành viên hội đồng, dù 6 quy trình đang "Chờ hội đồng thẩm định". Thẻ vai ghi "Hội đồng chuyên môn", màn hình ghi "Thư ký hội đồng" | Thành viên hội đồng thấy quy trình chờ thẩm định; nếu chỉ thư ký xử lý thì ghi rõ trên màn hình. Cần kiểm tra quy tắc phân việc | Cao |
| G14 | Nút Đồng ý của Trưởng khoa chạy ngay, không hỏi lại; nút Từ chối thì có hộp thoại | Thêm hộp xác nhận, có ô ý kiến tùy chọn | TB |
| G15 | Ghi ca bấm giờ lỗi khi gõ chức danh theo tên đang hiện: "Không thể tìm thấy Hàng #5: Chức danh: THU Điều dưỡng". Ca không được ghi | Chức danh là ô chọn, điền sẵn theo nhân lực của bước; thông báo lỗi dễ hiểu | Cao |
| G16 | Số phiếu bấm giờ nhảy từ 0051 lên 0116. Xem lại lúc 14:01: danh sách hiện đủ 7 phiếu, gồm cả phiếu vừa lập, nên nhiều khả năng do phiếu thử đã xóa | Xác nhận lý do nhảy số; nếu không phải do xóa thì kiểm tra danh sách có thiếu phiếu không | Thấp |
| G17 | "Phút đo được" hiện 0.13, nơi khác dùng dấu phẩy | Dùng dấu phẩy thống nhất | Thấp |
| G18 | Màn hình Tính giá `#tc.tg.kq`: danh sách lần tính dài, kết quả và thông báo hiện ở đầu trang trong khi thanh nút ở cuối trang | Danh sách cuộn riêng, kết quả luôn nằm cạnh; thông báo hiện gần nút vừa bấm | TB |
| G19 | Nút Kiểm ảnh chụp bật cả khi lần tính chưa khóa, bấm vào mới báo chưa có ảnh chụp | Làm mờ nút khi chưa khóa; đổi tên dễ hiểu, ví dụ "Kiểm tra số liệu đã khóa" | TB |
| G20 | Danh sách lần tính có 3 dòng trùng tên hoàn toàn; không hiện mã, ngày tạo, người tạo. Nhân bản tự đặt tên "(bản sao)" | Hiện mã lần tính, ngày tạo, người tạo; cho đặt tên khi nhân bản | TB |
| G21 | Khóa lần tính chạy ngay sau một lần bấm, không hỏi lại, sau đó không còn chạy hoặc khóa được. Chạy tính giá cũng chạy ngay | Hộp xác nhận nêu rõ hậu quả trước khi khóa; xác nhận trước khi chạy | Cao |
| G22 | "Dữ liệu còn thiếu" (`#tc.tg.thieu`, `#tv.thieu`) luôn hiện "Không có dữ liệu", không có ô chọn lần tính, chỉ có liên kết "Mở báo cáo trên Desk"; trong khi có lần tính tên "GV Biến thể V4 - thiếu đơn giá THUOCX" | Cho chọn lần tính và hiện dữ liệu còn thiếu của lần đó. Cần kiểm tra | TB |
| G23 | Ở chiều ngang 500 px: menu xuống 2–3 dòng; bảng định mức tràn ngang, cột Thành tiền và nút Xác nhận dòng bị cắt; Bàn so sánh giá tràn ngang; bộ lọc khoa ở Toàn viện là 16 nút chiếm gần hết màn hình | Menu thu gọn; bảng chuyển dạng thẻ hoặc cuộn ngang có cố định cột đầu; bộ lọc khoa là ô chọn | TB |
| G24 | Gửi lại sau khi bị từ chối: Trưởng khoa không thấy đây là lần gửi lại, không thấy lý do lần trước | Hiện "Gửi lại lần 2" kèm lý do từ chối trước đó | TB |
| G25 | Phương án giá của Trưởng khoa `#tk.pa` tải chậm, cùng nhóm với các màn hình chậm ở mục 2 | Tải dưới 1 giây, hoặc hiện khung chờ có bố cục | Thấp |

Bản ghi kiểm thử còn lại trong hệ thống (task D1):

- Quy trình `QT-THU-F002-B-K01-v1`, đang "Chờ hội đồng thẩm định".
- Phiếu bấm giờ `BG-THU-N51-B-K01-0116`, chưa có ca nào.
- Lần tính "Tính giá THU-N51-A 2026 (bản sao)", đã khóa, kết quả `SC-00051`.

### 7.5 Thử ở cỡ điện thoại và việc còn lại

Thực hiện 13:59–14:02 ngày 29/12/2026, chỉ xem, chiều ngang 500 px.

| Màn hình | Kết quả |
| :-- | :-- |
| Chọn vai `#chon` | Đạt. Thẻ xếp một cột, đọc tốt |
| Phiếu bấm giờ `#dd.phieu/BG-THU-N51-B-K01-0116` | Dùng được nhưng khó: "Bấm giờ" và "Ghi ca" trông như chữ thường, ô nhập nhỏ, đồng hồ chèn sát ô nhập (C8) |
| Trình soạn `#bs.soan/QT-THU-F002-B-K01-v1` | Đọc được. Menu xuống 2 dòng |
| Bàn so sánh giá `#tc.gia.ss` | Không đạt. Trang tràn ngang (G23) |
| Toàn viện `#gd.tq` | Đọc được. Bộ lọc khoa 16 nút chiếm gần hết màn hình (G23) |

Còn lại chưa thử, cần quyết định của người phụ trách trước khi làm:

- Hội đồng thẩm định → Giám đốc ban hành → thu hồi, trên bản ghi kiểm thử `QT-THU-F002-B-K01-v1` (bước hội đồng phải làm trên Desk vì G13).
- Tạo một bộ định mức thử, xác nhận và khóa.
- Nhờ AI soạn dự thảo trên một bản nháp thử.
- Nội dung tệp xuất Phụ lục II–V, PDF, Excel: cần tải tệp về.
- Nạp Excel: cần tệp mẫu.
- Phân quyền theo vai: cần tài khoản thử cho từng vai.
- Các màn hình Desk: chỉ cần rà nếu bệnh viện vẫn làm việc trên Desk trong giai đoạn đầu; nếu đưa hết lên /nc theo T1–T7 và T14 thì không cần.

### 7.6 Thử ba luồng còn lại, có dùng Desk

Thực hiện 14:05–14:16 ngày 29/12/2026, chỉ trên dữ liệu kiểm thử THU.

| Luồng | Kết quả |
| :-- | :-- |
| Hội đồng thẩm định → ban hành → thu hồi | Không làm được. `#hd.td` vẫn trống. Trên trình soạn Desk, `QT-THU-F002-B-K01-v1` báo "Chờ hội đồng thẩm định: Bước này không cần bạn thao tác." Theo hướng dẫn ở đó, thư ký hội đồng ghi kết luận. Cần tài khoản thư ký mới thử tiếp được (G13) |
| Nhờ AI soạn dự thảo | Đạt. Desk › Quy trình › "Soạn quy trình mới" mở trình hướng dẫn 3 bước Nguồn, Yêu cầu, Soạn. Với THU-N34-GLU, Khoa K01: bước Nguồn báo dịch vụ chưa có văn bản hướng dẫn của Bộ Y tế, phải đánh dấu "Tôi hiểu và muốn soạn tiếp"; bước Soạn chạy vài giây, tạo `QT-THU-N34-GLU-K01-v1` kèm thông báo "Chỉ có khung: chưa có văn bản của Bộ để chép", 1 đề xuất của AI, 8 mục "Chưa có căn cứ", 2 lỗi cần sửa. Dịch vụ có văn bản của Bộ đã thử ở mục 7.8 |
| Kiểm tra trước khi gửi, trên trình soạn Desk | Đạt. Bản nháp `QT-THU-N51-A-K01-v1` chưa có bước: "Phải sửa 1 lỗi: Chưa có bước nào ở giai đoạn Thực hiện", nút Gửi duyệt bị khóa. Kiểm tra nhất quán chạy được, trả 2 nhận xét |
| Tạo, xác nhận và khóa bộ định mức | Chưa làm. Tạo bộ định mức chỉ có trên Desk (`/app/nc-norm-set`), và các dịch vụ thử vừa tạo chưa có quy trình ban hành vì kẹt ở hội đồng. Hai bộ nháp THU đang có (`DM-THU-N51-B-K01-v2`, `DM-THU-N51-A-THU-KHOA-v2`) là của người khác, chỉ mở xem |

Phát hiện chính: **có hai giao diện song song.** Trình soạn Desk (`/desk/procedure-hub`) đã có thanh 5 bước, các cấp duyệt, kiểm tra trước khi gửi, sửa và sắp lại bước, thêm nguồn lực, trích dẫn, AI soạn dự thảo, lọc theo trạng thái, tên đứng trước mã, In PDF và DOCX. /nc thiếu hầu hết các thứ này. Nên chọn một giao diện chính và dùng lại thành phần đã có, thay vì làm mới trên /nc (task T15). Desk cũng lưu và hiện lý do từ chối ở dòng hoạt động, nên G9 và G10 chỉ là việc hiển thị trên /nc.

| # | Hiện tượng | Đề xuất | Mức |
| :-: | :-- | :-- | :-: |
| G26 | Mở trực tiếp `/app/nc-clinical-procedure/QT-THU-F002-B-K01-v1`, `/app/procedure-editor/…`, `/desk/procedure-editor/…` đều về trang chủ `/normcore`, không mở bản ghi. 34 màn hình /nc đang dựa vào liên kết "Mở trên Desk" | Liên kết mở đúng bản ghi hoặc đúng màn hình đích | Cao |
| G27 | Ô Tìm của Desk không tìm thấy `QT-THU-F002-B-K01-v1`; bộ lọc là danh mục ERP (Khách hàng, Nhà cung cấp, Mục, Hóa đơn) | Tìm được quy trình, dịch vụ, bộ định mức; bỏ danh mục không liên quan | TB |
| G28 | Menu "Thao tác khác" của trình soạn Desk không tự đóng, còn mở đè lên nội dung cả khi chuyển sang quy trình khác | Đóng khi bấm ra ngoài hoặc chuyển trang | Thấp |
| G29 | Form "Tạo quy trình" trong menu Thao tác khác bắt gõ mã dịch vụ và khoa, không gợi ý, và bỏ qua bước Yêu cầu, AI; trong khi "Soạn quy trình mới" có ô chọn tìm kiếm và trình hướng dẫn | Chỉ giữ một đường tạo quy trình | TB |
| G30 | Ô chọn dịch vụ và khoa có mục "Tạo Dịch vụ kỹ thuật", "Tạo Khoa phòng", "Tìm Kiếm Nâng Cao" | Ẩn với người soạn | Thấp |
| G31 | Dự thảo AI cho THU-N34-GLU chỉ có 1 bước "Kết thúc quy trình" với nội dung bàn giao người bệnh, không có bước Thực hiện | Khung theo mẫu xét nghiệm khi dịch vụ là xét nghiệm; có sẵn bước Thực hiện. Cần kiểm tra | Thấp |

Ghi thêm cho G15: bộ định mức `DM-THU-N51-B-K01-v2` cho thấy mã chức danh là THU-DD; phiếu bấm giờ chỉ hiện tên "THU Điều dưỡng" nhưng ô nhập cần mã.

Bản ghi kiểm thử tạo thêm ở lần này (đã ghi vào task D1): `QT-THU-N51-A-K01-v1` (Nháp, trống) và `QT-THU-N34-GLU-K01-v1` (Nháp, khung do AI tạo).

### 7.7 Thử nốt định mức, hội đồng, ban hành, thu hồi

Thực hiện 14:21–14:26 ngày 29/12/2026.

Để thử bước hội đồng, đã đổi tạm "Thư ký hội đồng" trong Tham số vận hành từ `thuky.hd@anbinh.demo` sang Administrator lúc 14:23 và trả lại như cũ lúc 14:25. Không tạo tài khoản mới.

| Luồng | Kết quả |
| :-- | :-- |
| Xác nhận từng dòng định mức `#tk.dm/DM-THU-N51-B-K01-v2` | Đạt. 3 dòng, mỗi lần báo "Đã xác nhận dòng L00x", số dòng còn lại giảm dần |
| Xác nhận chuyên môn cả bộ | Đạt. Trạng thái sang "Đã xác nhận chuyên môn". Chạy ngay, không hỏi lại (G33) |
| Tài chính khóa bộ định mức `#tc.kh` | Đạt. Hàng chờ hiện "1 bộ định mức chờ khóa" với Xem trên Desk, Khóa, Trả lại; bấm Khóa báo "Đã khóa DM-THU-N51-B-K01-v2". Chạy ngay, không hỏi lại (G33) |
| Hội đồng `#hd.td` khi là thư ký | Đạt. Hiện "6 quy trình chờ bạn quyết định" với Xem, Thông qua, Từ chối. Thông qua `QT-THU-F002-B-K01-v1` báo "Đã thông qua". Chạy ngay (G32) |
| Giám đốc ban hành `#gd.qd` | Đạt. Hộp "Ban hành quy trình" bắt nhập số quyết định và ngày hiệu lực; báo "Đã ban hành" |
| Giám đốc thu hồi `#gd.ds` | Đạt. Hộp "Thu hồi quy trình" bắt nhập lý do; báo "Đã thu hồi", bản ghi rời tab Đã ban hành |

Kết luận cho G13: hàng chờ hội đồng chỉ hiện với người đang được đặt làm Thư ký hội đồng. Thành viên hội đồng khác không có việc trên /nc.

| # | Hiện tượng | Đề xuất | Mức |
| :-: | :-- | :-- | :-: |
| G32 | Thông qua của hội đồng chạy ngay sau một lần bấm, không cần ý kiến hay kết luận. Danh sách dồn lên, nút Thông qua của quy trình kế tiếp nằm đúng chỗ vừa bấm | Hộp xác nhận có tên quy trình và ô kết luận; không dồn dòng ngay | Cao |
| G33 | Xác nhận chuyên môn và Khóa bộ định mức chạy ngay, không hỏi lại; khóa xong không sửa được | Hộp xác nhận nêu rõ hậu quả | Cao |
| G34 | Bộ `DM-THU-N51-B-K01-v2` có cả 3 dòng Đơn giá "—", tổng tạm tính 0 đ, bước S005 không có nguồn lực; vẫn xác nhận và khóa được, không cảnh báo | Cảnh báo dòng thiếu đơn giá và bước chưa có nguồn lực | TB |
| G35 | `QT-THU-F002-B-K01-v1` có 5/7 phần trống, bước chưa có nguồn lực, hội đồng không ghi ý kiến nào, vẫn đi hết chuỗi và được ban hành | Kiểm tra nội dung tối thiểu ở từng cấp duyệt. Làm cùng G1 | Cao |
| G36 | Hộp Ban hành và Thu hồi không ghi mã, tên dịch vụ, khoa, phiên bản của quy trình đang xử lý | Hiện các thông tin này trong hộp | TB |
| G37 | `#gd.ds` không có cột số quyết định, ngày hiệu lực; bộ lọc thiếu Chờ hội đồng, Chờ ban hành, Đã thu hồi | Thêm cột và đủ trạng thái | TB |
| G38 | Sau khi xác nhận chuyên môn, thanh dưới vẫn ghi "đủ điều kiện xác nhận chuyên môn"; cột Quy trình lặp phiên bản "QT-…-v1 · v1"; các nút Xem, Thông qua, Từ chối dính liền nhau | Sửa câu trạng thái, bỏ phần lặp, thêm khoảng cách nút | Thấp |

Điểm đã tốt, nên giữ: hộp Ban hành và hộp Thu hồi (task C6 hạ xuống mức Thấp).

Dữ liệu sau lần thử này (đã ghi vào task D1): `QT-THU-F002-B-K01-v1` đã ban hành với số quyết định thử KIEMTHU-01/QD-2026, hiệu lực 29/12/2026, rồi thu hồi. Bộ định mức `DM-THU-N51-B-K01-v2` có sẵn từ trước, nay đã được xác nhận chuyên môn và khóa.

### 7.8 Thử nốt: từ chối ở hội đồng và giám đốc, AI soạn với văn bản của Bộ, phương án giá, nhập Excel

Thực hiện 14:33–14:43 ngày 29/12/2026.

Để thử bước hội đồng, đã đổi tạm "Thư ký hội đồng" sang Administrator lúc 14:33 và trả về `thuky.hd@anbinh.demo` lúc 14:36.

| Việc thử | Kết quả |
| :-- | :-- |
| Gửi trưởng khoa khi chưa có bước nào, `QT-THU-N51-A-K01-v1` | Đạt. Bị chặn với lỗi "Quy trình chưa có bước nào ở giai đoạn 'Thực hiện'". Lỗi hiện ở đầu form, ngoài vùng nhìn (G39) |
| Gửi bản nháp do AI tạo, `QT-THU-N34-GLU-K01-v1` | Bị chặn vì còn đề xuất AI chưa xử lý; /nc không có chỗ xử lý đề xuất (G40) |
| Hội đồng từ chối `#hd.td` | Đạt. Hộp bắt nhập lý do, báo "Đã từ chối". Quy trình về thẳng "Nháp" của người soạn |
| Gửi lại, trưởng khoa đồng ý, hội đồng thông qua | Đạt. Không cấp nào thấy đây là lần gửi lại (G42) |
| Giám đốc từ chối `#gd.qd` | Đạt. Hộp bắt nhập lý do, quy trình về "Nháp" |
| Người soạn xem lại sau hai lần bị từ chối | Không đạt. Chỉ thấy "Nháp", không có lý do và cấp trả lại (G41) |
| AI soạn với dịch vụ có văn bản của Bộ | Đạt. Dịch vụ 28.10 "Plasmodium (Ký sinh trùng sốt rét) nhuộm soi định tính", Khoa K01. Bước Nguồn tự tìm quy trình 10 của 2633/QĐ-BYT theo tên dịch vụ. AI soạn xong sau chưa tới 1 phút, tạo `QT-28.10-K01-v1` gồm 5 phần văn bản và 3 bước, kèm "AI ghi chú" giải thích yêu cầu của người soạn đã có sẵn trong hướng dẫn. Còn 3 đề xuất của AI và 2 mục chưa có căn cứ phải xử lý trước khi gửi duyệt. Vấn đề chất lượng: G48, G49, G50 |
| Màn hình duyệt phương án giá `#gd.pa/PAG-2026-112` | Chỉ xem. Dòng dưới giá thành phải đánh dấu "Tôi đã xem dòng này" thì nút Phê duyệt mới bật. Không bấm Phê duyệt hay Từ chối vì các phương án đang chờ là dữ liệu thử của người khác (G44, G45) |
| Nhập dữ liệu từ Excel trên Desk | Chỉ xem. Trang ghi rõ 5 bước và câu "Chưa có gì được lưu cho tới khi bạn xác nhận". Trình duyệt thử không tải tệp lên được nên chưa chạy (G46) |

| # | Hiện tượng | Đề xuất | Mức |
| :-: | :-- | :-- | :-: |
| G39 | Bấm Gửi trưởng khoa ở cuối trang khi chưa đủ điều kiện: lỗi hiện ở đầu form, ngoài vùng nhìn. Hai lỗi in dính liền: "…giai đoạn 'Thực hiện'Bước S001 còn là đề xuất AI chưa xử lý" | Lỗi hiện cạnh nút hoặc trang cuộn tới chỗ lỗi; mỗi lỗi một dòng | TB |
| G40 | Bản nháp do AI tạo bị chặn gửi vì còn đề xuất AI chưa xử lý, nhưng /nc không có nút Chấp nhận hay Bỏ đề xuất, chỉ có Xóa bước | Mỗi bước do AI đề xuất có nút Chấp nhận, Sửa, Bỏ trên /nc. Làm cùng T15 | TB |
| G41 | Hội đồng và giám đốc từ chối: quy trình về "Nháp", người soạn không thấy lý do, không biết cấp nào trả lại; `#bs.ds` không có nhóm quy trình bị trả lại | Như G9, áp dụng cho cả ba cấp: khung "Bị trả lại" ghi cấp, người, thời điểm, lý do; thêm tab "Bị trả lại" | Cao |
| G42 | Gửi lại sau khi hội đồng từ chối: trưởng khoa và hội đồng thấy như quy trình mới, không có lý do lần trước, phiên bản vẫn là v1 | Như G24, áp dụng cho mọi cấp: ghi "Gửi lại lần n", cấp và lý do trả lại lần trước | TB |
| G43 | Hộp "Từ chối quy trình" không ghi mã hay tên dịch vụ, không cho biết quy trình sẽ về Nháp và phải duyệt lại từ trưởng khoa | Hộp ghi tên dịch vụ, khoa, phiên bản và nơi quy trình quay về. Làm cùng G36 | Thấp |
| G44 | Liên kết "Phương án giá chờ quyết định" (`#gd.pa`, `#tk.pa`) mở danh sách mọi phương án, đã duyệt lẫn với chờ phê duyệt, không lọc | Mặc định chỉ hiện "Chờ phê duyệt"; có bộ lọc trạng thái | TB |
| G45 | Màn hình duyệt phương án giá không có cột chênh lệch so với giá thành; nhãn "Cần căn cứ" không bấm được; thanh dưới ghi "Bước tiếp theo của phương án này." mà không nói bước gì; /nc không có nút tạo phương án giá | Thêm cột chênh lệch (đ và %); "Cần căn cứ" mở chỗ xem hoặc nhập căn cứ; thanh dưới ghi rõ việc cần làm; có nút tạo phương án trên /nc | TB |
| G46 | Trang Nhập dữ liệu từ Excel mở từ menu ghi cố định "Danh mục: Chức danh", không có ô chọn danh mục khác; danh sách Dịch vụ kỹ thuật có nút "Nhập từ Excel" riêng | Có ô chọn danh mục trên trang. Cần người thử nạp một tệp thật | Thấp |
| G47 | Thông báo "Đã gửi trưởng khoa", "Đã từ chối: …" còn hiện sau khi sang màn hình hoặc quy trình khác | Tắt khi đổi màn hình; thông báo luôn ghi mã bản ghi | Thấp |
| G48 | Dự thảo AI gộp cả 6 thao tác (làm tiêu bản, cố định, pha Giemsa, nhuộm, rửa, soi kính) vào một bước S001 "Các bước thực hiện", còn sót tiêu đề bảng "Các bước Nội dung" hai lần. Định mức gắn theo bước nên không tách được thời gian và vật tư cho từng thao tác | Mỗi dòng của bảng "Các bước" trong hướng dẫn thành một bước riêng, đúng thứ tự; bỏ chữ tiêu đề bảng | Cao |
| G49 | Bước Nguồn của trình soạn AI: khung trên ghi quy trình 10 của 2633/QĐ-BYT "đã chọn làm nguồn", ngay dưới ghi "0 mục hướng dẫn đã xác nhận, còn hiệu lực" và một bảng trống | Một danh sách nguồn duy nhất, ghi rõ nguồn nào sẽ được dùng; ẩn bảng khi trống | TB |
| G50 | Trong `QT-28.10-K01-v1`: mục "2.2. Thiết bị y tế" gồm cả thuốc nhuộm, cồn, găng tay, khẩu trang; phần Chuẩn bị ghi cồn 70% và 90%, bước thực hiện ghi cồn 96°; mục 5 và mục 6 của hướng dẫn gộp vào một phần | Người có chuyên môn đối chiếu với 2633/QĐ-BYT quy trình 10; nếu sai do trích thì sửa cách tách mục. Cần kiểm tra | TB |

Điểm đã tốt, nên giữ: hộp Từ chối bắt nhập lý do ở cả ba cấp; ô đánh dấu dòng dưới giá thành ở phương án giá; "AI ghi chú" sau khi soạn; trang nhập Excel có bước Kiểm tra trước bước Xác nhận ghi.

Dữ liệu sau lần thử này (đã ghi vào task D1): `QT-THU-N51-A-K01-v1` còn ở "Nháp", có 1 bước thử, đã qua hai lần từ chối thử. `QT-28.10-K01-v1` là bản nháp do AI soạn, tại Khoa K01.
