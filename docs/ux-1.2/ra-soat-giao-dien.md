# Rà soát giao diện Normcore và kết quả bản 1.2

> Ngày: 15/12/2026 · Căn cứ: AMD-UX12-01 · Mã nguồn đối chiếu "trước": nhánh `develop`, commit `f3348c3` · "Sau": nhánh `feat/ux-1.2-giao-dien-toi-gian`
> Ảnh trước, sau: bộ `anh-truoc-sau` giao kèm (không đưa vào repo vì dung lượng).

## 1. Phạm vi đã xem

| Hạng mục | Đã làm | Chưa làm |
| :-- | :-- | :-- |
| Nơi xem | Site thật asset.miyano.com.vn (chỉ xem, không ghi dữ liệu, 9 màn hình). Bản dựng thử trên máy làm việc: Frappe 16.66, dữ liệu mẫu tự tạo, có ghi dữ liệu. | Bản 1.2 chưa được cài lên site thật nên chưa xem trên dữ liệu của bệnh viện. |
| Vai trò | Quản trị, bác sĩ, trưởng khoa, tài chính, giám đốc (5 trên 10 lớp người dùng). | Kỹ thuật viên xét nghiệm, kế toán, hội đồng thẩm định, kiểm soát nội bộ, quản trị danh mục. |
| Màn hình | 23 trên 41: SCR-DSK-001, 005, 006, 007, 009, 010, 012, 013, 014, 015, 016, 020, 022, 023, 024, 026, 027, 032, 033, 037, 038, 039, 040. | 18 màn hình chưa mở: 002, 003, 004, 008, 011, 017, 018, 019, 021, 025, 028, 029, 030, 031, 034, 035, 036, 041. |
| Bề ngang, giao diện | 1366 × 768, 768 px, giao diện sáng và tối. | Điện thoại. |
| 4 luồng | Đi qua các màn hình của cả 4 luồng trên dữ liệu mẫu; đếm số lần bấm của 11 đường đi (mục 4). | Chưa đi trọn một luồng từ bản ghi trắng đến giá được duyệt trong một lần liền mạch; chưa thử với người dùng thật. |

## 2. Vấn đề chung

Mức ảnh hưởng: Cao (người dùng không làm tiếp được hoặc hiểu sai), Trung bình (làm được nhưng chậm, dễ nhầm), Thấp (thẩm mỹ).

| # | Vấn đề | Thấy ở | Mức | Đề xuất | Kết quả ở bản 1.2 |
| :-: | :-- | :-- | :-: | :-- | :-- |
| C1 | Không màn hình nào cho biết đang ở bước nào của chuỗi, không có nút đi tiếp. | 010, 013, 014, 022, 027 | Cao | Thanh chuỗi 4 bước và khối "Việc tiếp theo" dùng chung. | Đã làm ở 006, 007, 009, 010, 013, 014, 022, 023, 026, 027, 032. |
| C2 | 5 đến 9 nút ngang hàng ở đầu trang, không rõ nút chính; nút cuối bị cắt. | 006, 007, 010, 014, 022, 027 | Cao | Một nút chính theo trạng thái; phần còn lại vào menu ⋯. | Đã làm ở mọi form và trang thuộc 4 luồng. Nút "Lưu" của Desk vẫn đứng cạnh nút chính trên form còn sửa được. |
| C3 | Mã thay cho tên (mã dịch vụ, mã khoa, mã bộ định mức, mã quy trình). | 005, 006, 013, 014, 022, 027, 032 | Cao | Tên trước, mã nhỏ phía sau. | Một phần: đã làm ở trang chủ, thanh chuỗi, lưới định mức, bảng kết quả lần tính giá, bảng giải trình, bàn so sánh giá, tiêu đề trang tùy biến. Chưa làm ở bảng con và trường liên kết của form chuẩn, danh sách (cần khai trường tiêu đề trong DocType, ngoài phạm vi). |
| C4 | Thanh bên đổi theo phân hệ kỹ thuật (NC Core, NC Costing, NC Procedure, NC Benchmark). | Mọi màn hình | Cao | Một thanh bên duy nhất, nhóm theo việc. | Chưa làm (UXQ-07). Thanh chuỗi, khối "Việc tiếp theo" và lối "Về dịch vụ" giảm việc phải dùng thanh bên. |
| C5 | Thuật ngữ kỹ thuật không giải thích: "nhân k", "hệ số k", "cấp phát sinh", mã ảnh chụp, ký hiệu công thức, mã yêu cầu. | 001, 006, 014, 022, 023, 032, 033 | Cao | Đổi lời, thêm gợi ý ngắn, ẩn mã kỹ thuật. | Một phần: gợi ý dưới trường ở 007, 032, 033; khối k viết bằng chữ; mã ảnh chụp rời khỏi dải thông báo; menu "Cột" có giải thích từng cột. Nhãn trường trong DocType giữ nguyên. |
| C6 | Chuỗi của Desk dịch sai hoặc chưa dịch: "No." thành "Không", "Share" thành "Tỷ trọng", "Last Edited By You". | Form có bảng con | Trung bình | Ghi đè bản dịch trong app. | Đã làm: "STT", "Chia sẻ", "Bạn sửa lần cuối". Vài chuỗi khác của Desk còn tiếng Anh ("Attachments", "Tags", "Created By You", "Notification"). |
| C7 | Bảng tự dựng bị bóp cột, chữ xuống dòng từng từ, nhãn đè lên chữ. | 006, 022, 032 | Cao | Giảm cột, nhãn xuống dòng riêng. | Đã làm ở 006, 022, 023, 032. |
| C8 | Nhãn trạng thái chứa cả câu dài. | 001, 032 | Trung bình | Nhãn 1 đến 3 từ, giải thích bằng chữ thường. | Đã làm. |
| C9 | Bản ghi đã khóa vẫn hiện nút "Lưu". | 013, 020 | Trung bình | Ẩn "Lưu" khi chỉ đọc. | Đã làm ở bộ định mức đã khóa, đã thay thế và lần nhập kế toán đã chốt. Lần tính giá ở trạng thái Đã tính vẫn còn "Lưu". |
| C10 | Số lẻ thừa ("6,000", "0,000"); tiền ở lưới thiếu " đ". | 013, 014, 032 | Trung bình | Bỏ số 0 thừa; tiền kèm " đ". | Một phần: tiền ở lưới đã có " đ". Số lẻ thừa còn nguyên (độ chính xác khai trong DocType). |
| C11 | Trên site thật, gõ thẳng `/desk/price-compare` quay về trang chủ. | 026 | Cần kiểm tra | Xác định đường dẫn chuẩn. | Chưa kiểm tra trên site thật. Ở bản dựng thử, `/desk/price-compare?run=<lần tính>` mở đúng. |

## 3. Theo màn hình

| Màn hình | Vấn đề | Mức | Đề xuất | Kết quả ở bản 1.2 |
| :-- | :-- | :-: | :-- | :-- |
| Trang chủ (001) | 33 lối tắt xếp phẳng, phần lớn là cấu hình; không biết bắt đầu từ đâu. | Cao | Trang chủ là "Việc cần làm"; lối tắt thu gọn. | Đã làm. |
| | Bảng việc chờ không có nút; tiêu đề lặp ba lần; ghi chú giả định chen vào dòng số. | Trung bình | Mỗi việc một dòng có nút; một tiêu đề; ghi chú tách dòng. | Đã làm. |
| Danh sách dịch vụ (005) | Bộ lọc chiếm nửa màn hình; cột trùng; tên bị cắt. | Trung bình | Rút bộ lọc, bỏ cột trùng. | Chưa làm (UXQ-10). |
| Dịch vụ kỹ thuật (006) | Nút không theo tình trạng; không có lối mở bộ định mức hiện hành. | Cao | Một nút chính theo tình trạng chuỗi. | Đã làm. |
| | Thẻ chuỗi bị bóp; ô giá duyệt ghi "Chưa có" dù đã có giá chờ ngày áp dụng. | Cao | Thẻ chuỗi trọn bề ngang; ghi rõ ngày áp dụng. | Đã làm. |
| | Form dài, khối ít dùng luôn mở. | Trung bình | Thu gọn khối ít dùng. | Đã làm. |
| Quy trình kỹ thuật, form (007) | 6 nút và nhóm nút; không rõ việc chính là mở trình soạn hay ban hành. | Trung bình | Nút chính theo trạng thái. | Đã làm. |
| Trình soạn (009) | Ô chọn quy trình và hai nút tạo mới luôn hiện dù đang mở một quy trình. | Trung bình | Ẩn khi đã mở; đưa vào menu. | Đã làm. |
| Thẩm định và duyệt (010) | Nội dung hiện mã HTML thô; phần trống chiếm chỗ; 5 nút ngang hàng; nút "Lưu ý kiến" vỡ bố cục. | Cao | Hiện văn bản đã định dạng; "Chưa có nội dung"; còn nút chính và "Từ chối". | Đã làm. |
| Hàng đợi rà soát (012) | Nội dung dính sát mép trái. | Thấp | Thêm lề trang. | Đã làm (chỉ lề). |
| Bộ định mức, form (013) | Là bước đệm trước lưới; chỉ có trường mã. | Trung bình | Các lối đi mở thẳng lưới. | Đã làm. Form vẫn còn, nút chính là "Mở lưới định mức". |
| Lưới định mức (014) | 16 cột, cuộn ngang mất tiêu đề và cột nguồn lực. | Cao | Cột thiết yếu mặc định; ghim tiêu đề và cột đầu. | Đã làm. |
| | Mã dòng đứng đầu; cảnh báo thiếu không chỉ dòng nào; tổng tạm tính dễ hiểu sai; không có lối về dịch vụ. | Cao | Tên trước mã; liệt kê dòng thiếu; lối "Về dịch vụ". | Đã làm. |
| Phiếu bấm giờ (015) | Nút phụ ngang hàng nút lưu. | Thấp | Nút phụ vào menu. | Đã làm. Vùng chạm 44 px: không đổi, chưa đo lại trên máy tính bảng thật. |
| Bảng đối soát (024) | Dòng ghi chú của báo cáo chèn vào chỗ tiêu đề. | Thấp | Chuyển ghi chú xuống dưới bộ lọc. | Chưa làm (ghi chú do báo cáo phía máy chủ trả về). |
| Nhập số liệu kế toán (020) | Lần nhập đã chốt vẫn có "Lưu". | Trung bình | Ẩn "Lưu". | Đã làm. |
| Lần tính giá (022) | 7 nút trở lên; dải thông báo lộ mã băm; bảng kết quả 8 cột bị bóp. | Cao | Nút chính theo trạng thái; bảng gọn. | Đã làm. Khối thông tin đầu vào vẫn nằm dưới kết quả (thứ tự khối thuộc DocType). |
| Bảng giải trình (023) | Con số chính lẫn trong bảng; khối k dùng ký hiệu Qbn, Qnk. | Trung bình | Ba con số ở đầu; viết bằng chữ. | Đã làm. |
| Bàn so sánh giá (026) | Bộ lọc luôn mở; chưa có giá tham chiếu thì bảng trống không lời giải thích; mã trước tên. | Trung bình | Thu gọn bộ lọc; trạng thái trống có nút. | Đã làm. |
| Phương án giá (027) | Hai nút đen cạnh nút đỏ "Bỏ"; không rõ đang chờ ai. | Cao | Một nút chính; "Từ chối"; câu "Việc tiếp theo". | Đã làm. |
| | Bảng dòng giá chỉ có mã; tóm tắt trình bày như ghi chú; danh sách có hai cột "Trạng thái". | Trung bình | Hiện tên; tóm tắt thành con số. | Chưa làm (UXQ-09, UXQ-10). |
| Hệ thống xét nghiệm (032) | Ba trường tỷ lệ không có gợi ý; nhãn trạng thái là cả câu. | Trung bình | Gợi ý; nhãn ngắn. | Đã làm. |
| | Danh sách toàn mã. | Cao | Tên dịch vụ kèm tên máy. | Chưa làm (UXQ-10). |
| | Ô "Bộ định mức hiện hành" ghi "Chưa có" dù hệ thống đã có bộ định mức đã khóa. | Cần kiểm tra | Xác định là dữ liệu hay cách tính của API. | Không sửa (API `get_status` trả về, ngoài phạm vi). Thanh chuỗi trên form hiện đúng bộ đã khóa của hệ thống. Cần người phụ trách nghiệp vụ xem lại. |
| Kế hoạch chất lượng (033) | Gợi ý chứa ký hiệu "D" và mã FR-QC-006. | Thấp | Viết lại gợi ý. | Đã làm. |
| Nhập dữ liệu từ Excel (037) | Bốn nút ngang hàng, không rõ thứ tự. | Trung bình | Nút chính đi theo bước; dòng hướng dẫn. | Đã làm. |
| Kết quả bấm giờ (016), Đối soát vật chất (038), Thiếu dữ liệu (039), Độ nhạy (040) | Không thấy vấn đề lớn; 040 mở trực tiếp chỉ có lời hướng dẫn. | Thấp | Giữ. | Không đổi. |

## 4. Số lần bấm, trước và sau

Cách đo: một kịch bản tự động bấm lần lượt vào các phần tử đang hiện trên màn hình, trên cùng dữ liệu mẫu, lần lượt với bản "trước" và bản "sau"; đếm số lần bấm cho tới khi màn hình đích hoặc hộp xác nhận mở ra. Không tính việc nhập liệu và bấm xác nhận cuối vì hai bản giống nhau. Đây là số lần bấm, không phải thời gian làm việc của người dùng thật.

| Luồng | Đường đi | Trước | Sau |
| :-: | :-- | :-: | :-: |
| 1 | Bác sĩ: trang chủ → trình soạn của quy trình đang soạn | 3 | 3 |
| 1 | Trưởng khoa: trang chủ → hộp duyệt quy trình | 2 | 2 |
| 1 | Giám đốc: trang chủ → hộp ban hành quy trình | 2 | 2 |
| 2 | Trưởng khoa: trang chủ → lưới định mức đang lập | 6 | 3 |
| 2 | Lưới định mức đã khóa → bảng giải trình giá thành | 2 | 1 |
| 2 | Lần tính giá đã tính → bảng đối soát | 1 | 1 |
| 2 | Lần tính giá đã khóa → bảng đối soát | 1 | 2 |
| 3 | Lần tính giá đã khóa → bàn so sánh giá | 2 | 1 |
| 3 | Trưởng khoa: trang chủ → hộp xác nhận phương án giá | 2 | 2 |
| 4 | Dịch vụ → hệ thống xét nghiệm → kế hoạch chất lượng | 3 | 3 |
| 4 | Hệ thống xét nghiệm → lưới định mức của hệ thống đó | 3 | 1 |
| 4 | Lần tính giá đã tính → đối soát vật chất | 1 | 1 |
| 4 | Lần tính giá đã khóa → đối soát vật chất | 1 | 2 |
| | **Cộng** | **29** | **24** |

Nhận xét: phần giảm nằm ở chỗ đi từ bước này sang bước kế tiếp của chuỗi (trước đây phải đổi phân hệ ở thanh bên). Ba đường đi từ trang chủ tới việc đang chờ duyệt không đổi vì bản trước đã có bảng "Việc chờ xử lý". Hai đường đi tăng một lần bấm: các báo cáo đối soát của lần tính giá đã khóa chuyển vào menu ⋯ theo nguyên tắc "hành động phụ vào menu". Hai dòng "đã tính" của bản "trước" không chạy bằng kịch bản mà suy từ mã nguồn (hai nút này luôn hiện ở đầu trang, như đã đo ở trạng thái đã khóa).

## 5. Kiểm tra

| Việc kiểm tra | Kết quả |
| :-- | :-- |
| `pytest normcore/tests/unit normcore/tests/golden` | Trước: 1385 đạt. Sau: 1382 đạt, 3 không đạt. Ba test không đạt là ba test canh giữ so thư mục `norm_grid/` với `origin/develop` (xem AMD-UX12-01); chúng báo lỗi cho mọi thay đổi ở lưới định mức cho tới khi nhánh được gộp. Cập nhật 16/12/2026: chủ dự án quyết sửa ba test này để chỉ canh `normcore/api/norm.py` (DEF-UX12-01). |
| Bộ golden | `docs/golden/golden_engine.py` và `golden_cls.py`: kết quả in ra giống từng byte giữa bản trước và bản sau. Không tệp nào dưới `docs/golden`, `normcore/tests`, `normcore/api` hay mã tính giá bị sửa. |
| Bộ test trên site (Frappe 16.66, site trắng) | 2413 test. Trước: 18 test không đạt (lỗi môi trường dựng thử: thư điện tử, trang đăng nhập, hàng đợi, `total_fields`). Sau: 21 test không đạt, gồm đúng 18 test đó và 3 test canh giữ nói trên; không có test nghiệp vụ nào đổi kết quả. Một lần chạy trước đó có thêm 4 test tìm kiếm thư viện không đạt trong lúc máy chủ cơ sở dữ liệu đang bận việc khác; chạy lại riêng và chạy lại toàn bộ đều đạt. |
| `scripts/check_conventions.py` | Đạt. |
| `docs/tools/build_rtm.py docs` | 0 vấn đề, kết quả giống trước khi sửa tài liệu. |
| Phạm vi tệp đã sửa | Chỉ tệp giao diện (`.js`, `.vue`, `.css`, phông, bản dịch, khối HTML trang chủ), `hooks.py` (thêm một dòng nạp CSS) và `hook_registry/UX-12.json` (nạp ba tệp JS). Không sửa DocType, workflow, phân quyền, API. |
| Tương phản chữ | Đo bằng máy trên 15 màn hình, giao diện sáng và tối: mọi thành phần tự dựng và gợi ý dưới trường đạt từ 4,5:1 trở lên (thấp nhất 4,54:1 ở giao diện sáng, 5,11:1 ở giao diện tối). |
| Bàn phím | Nút "Việc tiếp theo", lối "Mở" của thanh chuỗi, menu "Cột", khối bộ lọc, menu "Thao tác khác": tới được bằng Tab, kích hoạt bằng Enter, có viền focus 2 px. |
| 1366 × 768 và 768 px | Đã chụp các màn hình đã sửa ở cả hai bề ngang. |
| Vùng chạm 44 px trên phiếu bấm giờ | Không đổi ở bản 1.2; chưa đo lại. |

## 6. Việc còn lại

1. Cài nhánh lên site thử, xem lại bằng dữ liệu thật và đủ 10 lớp người dùng (UXQ-11).
2. Thanh bên hợp nhất (UXQ-07).
3. Danh sách: cột và bộ lọc mặc định (UXQ-10).
4. Tên thay cho mã ở bảng con, trường liên kết; số lẻ thừa (UXQ-09). Cần sửa DocType nên phải có quyết định riêng.
5. 18 màn hình chưa mở (mục 1), trong đó có hai hộp thoại thuộc luồng: yêu cầu soạn dự thảo (008) và xuất hồ sơ (028).
6. Ô "Bộ định mức hiện hành: Chưa có" ở Hệ thống xét nghiệm: cần người phụ trách nghiệp vụ xác nhận.
7. Lỗi có sẵn, không thuộc đợt này: `bench migrate` dừng ở `normcore.setup.ensure_list_view_settings` trên Frappe 16.66 (thiếu cột `total_fields`).
