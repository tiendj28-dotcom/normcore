# AMD-NORM115-01 — Sửa lỗi và hoàn thiện giao diện `/nc` theo kết quả rà soát ngày 29/12/2026

> **[NORM-115]** Mã đổi từ `AMD-NCRS-01` thành `AMD-NORM115-01` khi giao qua issue NORM-115 (29/12/2026). Nội dung phiếu giữ nguyên bản chủ dự án gửi. Thiết kế xử lý: `docs/features/NORM-115/technical-design.md`, `ui-design.md`, `tasks.md`. Sửa data-model đi kèm: AMD-NORM115-02. Giả định: `docs/decisions/assumptions/NORM-115.md`. Mâu thuẫn: CF-NORM115-01.
> Yêu cầu cập nhật NormCore · 29/12/2026 · Người giao: chủ dự án · Người thực hiện: Tiến (dev IT) · Trạng thái: bản soạn, chờ chủ dự án duyệt và giao qua ticket Helpdesk.
> Mã phiếu là mã tạm. Khi tạo issue, đổi theo quy tắc tiền tố việc của kho mã (`AMD-NORM<số issue>-01`). Đặt trong kho mã: `docs/decisions/amendments/`, kèm hai tệp nguồn dưới đây.
> Nguồn: `AMD-NORM115-01-ra-soat.md` (tài liệu rà soát: bằng chứng và kịch bản thử) và `AMD-NORM115-01-phu-luc-a.md` (Phụ lục A: đủ 93 việc, có hiện tượng và kết quả mong muốn).
> Liên quan: AMD-NORM114-01 (bề mặt `/nc`), `docs/features/NORM-114/ui-design.md`, AMD-QTKT-UI-02 (trang riêng của phân hệ Quy trình), AMD-ND192-01 (ticket Helpdesk 5171).
> Đã đối chiếu các phiếu sửa đổi trên nhánh `develop`, commit `f3436be` (29/12/2026). Chưa đọc mã của `/nc`; chỗ sửa trong mã do Tiến xác định.

## 1. Việc cần làm

Ngày 29/12/2026, theo yêu cầu của chủ dự án, BA rà soát `https://asset.miyano.com.vn/nc` bằng tài khoản Administrator: mở 53 màn hình của 12 vai và chạy thử chuỗi quy trình, định mức, tính giá trên dữ liệu kiểm thử THU. Chuỗi nghiệp vụ chạy thông và số liệu khớp. Còn 93 việc phải xử lý trước khi đưa cho bệnh viện dùng.

| Đợt | Nội dung | Số việc | Mức |
| :-: | :-- | :-: | :-- |
| 1 | Lỗi mức Cao và an toàn thao tác | 22 | 22 Cao |
| 2 | Dễ dùng trên các màn hình đang có | 49 | 2 Cao, 36 Trung bình, 11 Thấp |
| 3 | Đưa việc đang phải làm trên Desk lên `/nc` | 13 | 4 Cao, 8 Trung bình, 1 Thấp |
| 4 | Kiểm tra và dọn dữ liệu kiểm thử | 8 | 3 Trung bình, 5 Thấp |
| Ngoài phiếu | T13, nhóm tự chủ theo Nghị định 192/2026: đã giao ở AMD-ND192-01 | 1 | 1 Trung bình |

Làm theo thứ tự đợt. Xong mỗi đợt thì báo để chủ dự án rà soát lại trước khi sang đợt sau. Hạn của từng đợt: chủ dự án ghi trong ticket.

## 2. Thay đổi so với AMD-NORM114-01

AMD-NORM114-01 dựng `/nc` với hai giới hạn: không thêm logic nghiệp vụ và không thêm API; chức năng chưa có API thì hiện chỉ đọc, kèm nút "Mở trên Desk". Rà soát cho thấy hai hệ quả: 34/53 màn hình phải sang Desk để làm việc chính, và các liên kết "Mở trên Desk" đều rơi về trang chủ (G26).

Phiếu này nới hai giới hạn đó:

- `/nc` được gọi các API ghi sẵn có của trình soạn quy trình, lưới định mức, tính giá, phương án giá.
- Được thêm API whitelisted mới trong `normcore/api/` khi chưa có, với điều kiện gọi lại hàm nghiệp vụ sẵn có và kiểm quyền ở server.

Vẫn giữ: công thức tính giá và `docs/golden/` không đổi; quyền theo vai không đổi; màu và thành phần của `/nc` chỉ áp trong `/nc`.

Thay đổi nghiệp vụ được phép trong phiếu này:

| Việc | Thay đổi |
| :-- | :-- |
| G1, G35 | Kiểm tra nội dung trước khi gửi và ở từng cấp duyệt (Q3) |
| G2 | Người soạn rút lại khi trưởng khoa chưa xử lý (Q4) |
| G3, G10 | Thêm sự kiện nhật ký: lưu nội dung; thêm, sửa, xóa bước; từ chối kèm lý do |
| G13 | Ai thấy hàng chờ hội đồng (Q2) |
| G34 | Cảnh báo khi xác nhận hoặc khóa bộ định mức có dòng thiếu đơn giá, bước chưa có nguồn lực |
| L4 | Điều kiện gắn cờ "Dưới giá thành" ở phương án giá (Q5) |
| L5 | Cách đếm chỉ số "Đã duyệt giá" |
| G48 | Cách AI tách bước từ bảng "Các bước" của hướng dẫn (Q6) |

Việc phải sửa trên Desk: G26 (đường dẫn), G27 đến G30 (trình soạn Desk), G48 và G49 (trình soạn AI). Test canh "tệp giao diện Desk không đổi" của NORM-114 cần cập nhật phạm vi cho các việc này.

## 3. Điểm cần chủ dự án chốt

Mỗi điểm đã có cách làm tạm, không chặn Đợt 1 và Đợt 2.

| Mã | Câu hỏi | Tạm làm |
| :-: | :-- | :-- |
| Q1 | T15: nhân viên bệnh viện làm việc hằng ngày trên `/nc` hay trên Desk? AMD-NORM114-01 ghi Desk là bề mặt chính | `/nc` là nơi làm việc của 12 vai; Desk giữ cho quản trị và danh mục. `/nc` dùng lại API và thành phần của trình soạn Desk, không viết lại. Chốt trước khi bắt đầu Đợt 3 |
| Q2 | G13: thành viên hội đồng có thấy hàng chờ thẩm định không, hay chỉ thư ký | Thành viên thấy danh sách và ghi ý kiến; chỉ thư ký bấm Thông qua, Từ chối. Màn hình ghi rõ ai là thư ký |
| Q3 | G1, G35: nội dung tối thiểu để gửi và để duyệt | Dùng đúng bộ "Kiểm tra trước khi gửi" của trình soạn Desk. Lỗi thì chặn. Phần văn bản trống và bước chưa có nguồn lực là cảnh báo, hiện số lượng ở hộp xác nhận của từng cấp duyệt |
| Q4 | G2: có cho người soạn rút lại quy trình đã gửi không (thêm một chuyển trạng thái) | Làm hộp xác nhận trước; nút "Rút lại" chờ chốt |
| Q5 | L4: giá làm tròn thấp hơn giá thành vài chục đồng có coi là dưới giá thành không | Không đổi quy tắc làm tròn. Không gắn cờ khi chênh lệch nhỏ hơn bậc làm tròn; ghi "chênh do làm tròn". Phụ lục A ghi "làm tròn lên"; cách đó đổi số của golden nên chờ chốt |
| Q6 | G48: mức tách bước của dự thảo AI | Mỗi dòng của bảng "Các bước" trong hướng dẫn là một bước; "Nhận định kết quả" là bước riêng |
| Q7 | D1, C14: xóa dữ liệu kiểm thử nào | Chỉ xóa các bản ghi nêu ở D1. Dữ liệu Smoke, dữ liệu THU khác, "mua bán trao đỏi", "viêm da" chờ chủ dự án xác nhận. Không đụng dữ liệu vàng GV và dữ liệu demo An Bình |

## 4. Gói việc

Mỗi gói là một issue và một nhánh. Hiện tượng và kết quả mong muốn của từng mã ở Phụ lục A.

### Đợt 1 — Lỗi mức Cao và an toàn thao tác (22 việc)

| Gói | Việc | Xong khi |
| :-- | :-- | :-- |
| 1A Luồng soạn và duyệt quy trình | G1, G2, G4, G9, G13, G32, G35, G41, L3 | Gửi duyệt và từng cấp duyệt có hộp xác nhận ghi tên dịch vụ, khoa, phiên bản. Quy trình có lỗi bị chặn kèm danh sách lỗi; phần trống có cảnh báo. Người soạn thấy cấp, người, thời điểm và lý do trả lại. Hàng chờ hội đồng theo Q2. Sửa và sắp lại được bước trên `/nc`. Nội dung nhập từ Desk hiện đúng định dạng |
| 1B Nhật ký | L2, G3, G10 | Danh sách mặc định xếp mới nhất trước, có phân trang và tổng số dòng. Có sự kiện lưu nội dung, thêm, sửa, xóa bước. Sự kiện từ chối có tên riêng và hiện lý do |
| 1C Định mức và bấm giờ | G15, G33 | Ghi được ca bấm giờ với chức danh chọn từ danh sách. Xác nhận chuyên môn và Khóa bộ định mức có hộp xác nhận nêu hậu quả |
| 1D Tính giá và phương án giá | L4, L5, L6, G21, T8 | Không còn cờ "Dưới giá thành" do làm tròn. Thẻ "Đã duyệt giá" đếm đúng. Bảng giải trình dùng nhãn tiếng Việt, chia theo bước, cơ cấu đủ 100%. Khóa lần tính và Chạy tính giá có hộp xác nhận. Mười màn hình của Tài chính kế toán mở được từ menu |
| 1E Toàn bộ `/nc` | L1, G26 | So sánh phiên bản in số thay cho JSON. Mọi liên kết "Mở trên Desk" mở đúng bản ghi hoặc màn hình đích |
| 1F AI soạn dự thảo | G48 | Dự thảo cho dịch vụ 28.10 từ 2633/QĐ-BYT quy trình 10 có 6 bước thực hiện riêng, đúng thứ tự, và một bước nhận định kết quả; không còn chữ "Các bước Nội dung" |

Hộp xác nhận làm theo mẫu hộp Ban hành và hộp Thu hồi đang có trên `/nc`, và theo nguyên tắc "Xác nhận hành động không đảo ngược" ở `ux-foundations.md` mục A5.

### Đợt 2 — Dễ dùng trên các màn hình đang có (49 việc)

Làm C1 và C2 trước: hai việc mức Cao, ảnh hưởng mọi màn hình.

| Gói | Việc | Xong khi |
| :-- | :-- | :-- |
| 2A Trình soạn và các màn duyệt (16) | L7, G8, L8, G5, G6, G7, G12, G14, G24, G36, G37, G38, G39, G42, G43, C6 | Thông báo lỗi đúng ô còn thiếu và hiện cạnh nút vừa bấm. Lưu và thêm bước không tải lại trang. Mọi cấp thấy quy trình gửi lại kèm lý do lần trước. Nút Xem của người duyệt mở màn hình có sẵn nút quyết định |
| 2B Định mức và bấm giờ (7) | L9, L12, G17, G34, C4, C5, C8 | Đơn giá ghi rõ đơn vị. Xác nhận được nhiều dòng một lần. Bộ định mức thiếu đơn giá có cảnh báo trước khi xác nhận, khóa. Phiếu bấm giờ dùng được trên máy tính bảng |
| 2C Tính giá, giải trình, phương án giá (10) | L11, G18, G19, G20, G25, G44, G45, T11, C9, C11 | Lần tính phân biệt được bằng mã, ngày, người tạo. Kết quả và thông báo nằm cạnh nút vừa bấm. "Phương án giá chờ quyết định" chỉ hiện phương án đang chờ. Màn hình duyệt giá có cột chênh lệch so với giá thành |
| 2D Toàn bộ `/nc` (11) | C1, C2, C3, C7, C10, C12, C13, L10, G23, G47, T12 | Tên đứng trước, mã để phụ. Không còn ô bắt gõ mã. Danh sách có lọc, sắp xếp, phân trang. Không còn từ kỹ thuật và mã tiếng Anh trên giao diện. Dùng được ở chiều ngang 500 px |
| 2E Trình soạn Desk và trình soạn AI (5) | G27, G28, G29, G30, G49 | Chỉ còn một đường tạo quy trình. Ô Tìm ra quy trình, dịch vụ, bộ định mức. Bước Nguồn hiện một danh sách nguồn thống nhất |

### Đợt 3 — Đưa việc đang phải làm trên Desk lên `/nc` (13 việc)

Bắt đầu sau khi chủ dự án chốt Q1.

| Gói | Việc | Xong khi |
| :-- | :-- | :-- |
| 3A Soạn quy trình | T15, T1, T2, G40, T7 | Người soạn làm trọn trên `/nc`: nhờ AI soạn dự thảo, chấp nhận hoặc bỏ đề xuất của AI, sửa bước, gán nguồn lực, tạo phiên bản mới, tải PDF và DOCX |
| 3B Hội đồng | T3 | Ghi ý kiến theo từng bước trên `/nc` |
| 3C Định mức | T6 | Tạo và sửa bộ định mức trên `/nc` |
| 3D Tài chính kế toán | T4, T5, T10 | Nạp và chốt số liệu kế toán, sản lượng. Có gợi ý và kịch bản điều chỉnh giá. Phương án giá có giá hiện hành, phần trăm thay đổi, tác động doanh thu |
| 3E Thông báo và việc cần làm | T9, G11 | Mỗi người có hộp việc cần làm, và có thông báo khi quy trình bị trả lại hoặc đến lượt duyệt |
| 3F Các vai còn lại | T14 | Kỹ thuật viên trưởng, Quản lý nguồn lực, Quản lý văn bản, Quản trị làm được việc chính trên `/nc` |

### Đợt 4 — Kiểm tra và dọn dữ liệu (8 việc)

| Gói | Việc | Xong khi |
| :-- | :-- | :-- |
| 4A Kiểm tra | K1, G16, G22, G31, G46, G50 | Mỗi mã có kết luận: lỗi thật, kèm bản sửa; hoặc đúng thiết kế, kèm giải thích. G50 cần người có chuyên môn xét nghiệm đối chiếu với văn bản gốc |
| 4B Dọn dữ liệu kiểm thử | D1, C14 | Xóa theo Q7, sau khi chủ dự án xác nhận danh sách |

## 5. Ràng buộc khi làm

- Thử trên dữ liệu kiểm thử THU và Khoa K01. Không sửa dữ liệu vàng GV và dữ liệu demo An Bình.
- Lỗi logic phải có test tự động: L4, L5, G1, G3, G10, G13, G15, G34, G35, G48. Toàn bộ test cũ đạt, không đổi giá trị mong đợi của golden.
- Nhãn và thông báo bằng tiếng Việt, theo `design.md` mục 5. Dùng đủ cụm "định mức kinh tế kỹ thuật", không viết tắt.
- Không tự đổi quy tắc nghiệp vụ ngoài bảng ở mục 2. Gặp chỗ phải đổi thì hỏi lại trên ticket.
- "Thư ký hội đồng" trong Tham số vận hành đang là `thuky.hd@anbinh.demo`. Đổi thì báo trước.

## 6. Tiến cần cung cấp để rà soát tiếp

Năm phần sau chưa rà soát được:

1. Tài khoản thử cho từng vai trong 10 vai trò NC, gắn với Khoa K01, để kiểm phân quyền. Mật khẩu gửi riêng cho chủ dự án.
2. Kết quả tự thử nạp Excel bằng tệp mẫu của từng danh mục (G46).
3. Một bộ tệp xuất mẫu: Phụ lục II đến V, PDF và DOCX quy trình, để chủ dự án đọc nội dung.
4. Một phương án giá và một bộ định mức nháp trên dữ liệu THU, để chủ dự án thử Phê duyệt, Từ chối, xác nhận và khóa.
5. Commit đang chạy trên `asset.miyano.com.vn`.

## 7. Nghiệm thu từng đợt

- [ ] Mọi mã của đợt đạt "Kết quả mong muốn" ở Phụ lục A; mã chưa làm có lý do.
- [ ] Chạy lại được kịch bản đầu cuối trên dữ liệu THU (tài liệu rà soát mục 7): tạo nháp, thêm và sửa bước, gửi, trưởng khoa từ chối, gửi lại, đồng ý, hội đồng thông qua, ban hành, lập phiếu bấm giờ, ghi ca, xác nhận và khóa bộ định mức, chạy tính giá, khóa lần tính.
- [ ] Test tự động đạt; có `docs/as-built/` cho từng issue.
- [ ] Tiến trả lời trên ticket: PR, mã đã xong, mã chưa xong. Chủ dự án rà soát lại trên site rồi mới đóng đợt.
