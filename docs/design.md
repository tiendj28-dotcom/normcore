# Design: Normcore (quy ước giao diện)

> Status: Draft · Version: 1.2 · Last updated: 2026-12-15
> Nguồn gốc: hệ thiết kế có sẵn của Frappe Desk v15 (khung thành phần bắt buộc theo ràng buộc C-01 và ADR-010). Tệp này không định nghĩa bộ token riêng và không có `tokens.json`: giá trị màu, chữ, khoảng cách lấy từ biến CSS của Desk tại thời điểm chạy.
> Khoảng trống đã biết: chưa có nhận diện thương hiệu riêng (UXQ-01); chưa có mẫu bản in quy trình (TBD-04).
> Bản 1.1 thêm nhãn trạng thái và thành phần của phân hệ E (cận lâm sàng). Phần thêm mang nhãn **[1.1]**.
> AMD-QTKT-UI-01: trình soạn quy trình (SCR-DSK-009, 010) dùng bảng màu Medcons qua biến `--nc-*`; phần thêm mang nhãn **[QTKT-UI]**.
> Bản 1.2 (AMD-UX12-01): hướng thị giác đổi sang tối giản; thêm phông Be Vietnam Pro, quy tắc nút, thanh chuỗi 4 bước, khối "Việc tiếp theo", gợi ý dưới trường, cột tùy chọn; đối chiếu biến CSS với Desk v16. Phần thêm, sửa mang nhãn **[1.2]**.

## 1. Hướng thị giác

Giao diện làm việc trung tính của Desk. **[1.2]** Tối giản thay cho mật độ cao: mỗi màn hình một việc chính và một nút chính, nhiều khoảng trống, tối đa một màu nhấn (màu nút chính của Desk); màu khác chỉ dùng cho trạng thái và luôn kèm chữ. Normcore không thêm màu hay bo góc riêng; phông chữ là Be Vietnam Pro (mục 2). Mục tiêu là người dùng Frappe không thấy khác biệt giữa form chuẩn và các trang tùy biến (ba trang ở bản 1.0; **[1.1]** thêm trang nhẹ phân tích độ nhạy).

**[NORM-114]** Quy tắc màu, bo góc riêng của bề mặt `/nc` ở `docs/features/NORM-114/ui-design.md` mục 2; các mục khác của tệp này (tiếp cận, câu chữ, định dạng số) vẫn áp cho `/nc`.

## 2. Giá trị thiết kế

Chỉ dùng biến CSS của Desk trong mã giao diện tùy biến; không viết mã màu cứng. **[QTKT-UI]** Riêng trình soạn quy trình dùng biến `--nc-*` khai một chỗ ở `normcore/public/css/normcore.css`, có giá trị cho giao diện sáng và tối; thành phần Vue vẫn không viết mã màu.

| Vai trò | Biến của Desk |
| :-- | :-- |
| Chữ chính, chữ phụ | `--text-color`, `--text-muted` |
| Nền trang, nền thẻ | `--bg-color`, `--card-bg` |
| Đường viền | `--border-color` |
| Nền nhấn nhẹ (dòng đề xuất) | `--bg-light-gray` hoặc biến tương đương của bản Desk đang dùng |
| Màu chính của nút | `--primary` |
| Bo góc, khoảng cách | `--border-radius`, `--padding-sm`, `--padding-md`, `--padding-lg` |
| Phông chữ **[1.2]** | `--font-stack`, đặt lại ở `normcore/public/css/normcore.css` thành Be Vietnam Pro (400, 500, 600, 700; tệp phông nằm trong app, giấy phép OFL) |
| Chữ số trong cột **[1.2]** | `font-variant-numeric: tabular-nums`, không dùng phông đơn cách |
| Nhấn mạnh trên nền (ô bước hiện tại, viền focus) **[1.2]** | `--text-color` (tự đảo ở giao diện tối); không dùng `--primary` làm màu viền vì biến này không đảo ở giao diện tối |

Tên biến cần được đối chiếu với bản Frappe v15 thực tế khi dựng trang đầu tiên; nếu một biến không tồn tại, dùng lớp tiện ích tương ứng của Desk. **[1.2]** Đã đối chiếu với v16 (16.66): các biến trên đều tồn tại. Khác biệt cần nhớ: nút của v16 là `es-button` với `data-variant="solid"` (nút chính) hoặc `"subtle"` (nút thường); màu chữ gợi ý `.help-box` của Desk chỉ đạt 4,17:1 nên form Normcore đặt lại bằng `--text-muted`; chữ trong nhãn xanh dương của Desk đạt 4,18:1 nên trong thanh chuỗi chữ nhãn dùng `--text-color`.

## 3. Thành phần và trạng thái

**Nhãn trạng thái (indicator pill của Desk).**

| Trạng thái | Màu indicator |
| :-- | :-- |
| Nháp, Đề xuất, Chưa lập | `gray` |
| Chờ trưởng khoa duyệt, Chờ hội đồng thẩm định, Chờ ban hành, Chờ khoa xác nhận, Chờ phê duyệt, Đang lập, Đang tính | `orange` |
| Đã xác nhận chuyên môn, Đã tính, Đã duyệt nội bộ chờ trình | `blue` |
| Đã ban hành, Đã khóa, Đã chốt, Đã duyệt, Đã xác nhận, Còn hiệu lực; **[1.1]** Đang dùng, Còn hạn, Đã xác minh, Đã đối soát | `green` |
| Đã thay thế, Hết hiệu lực, Loại bỏ; **[1.1]** Ngừng dùng | `darkgrey` |
| Lỗi, Tính lỗi, Đã thu hồi, Vượt ngưỡng; **[1.1]** Hết hạn | `red` |
| Cần rà soát, Cần cập nhật, Cảnh báo, Chưa hiệu lực; **[1.1]** Sắp hết hạn, Chưa xác minh, Chưa đối soát, Ước tính từ kế hoạch, Sản lượng thấp | `yellow` |

**[1.1]** "Hết hạn" (hồ sơ tuân thủ của thiết bị, màu đỏ) khác "Hết hiệu lực" (văn bản, màu xám đậm): hồ sơ hết hạn là việc phải xử lý, văn bản hết hiệu lực là trạng thái lưu trữ.

**Nhãn quan hệ trích dẫn.** "Theo hướng dẫn": `green`. "Khác biệt": `orange`. "Chưa có căn cứ": `red`.

**Dòng đề xuất của AI.** Nền nhấn nhẹ, nhãn "Đề xuất" màu `purple`, hai nút nhỏ "Chấp nhận" và "Bỏ". Sau khi chấp nhận, dòng trở về dạng thường. **[1.1]** Dùng cùng kiểu này cho đề xuất định mức và kế hoạch chất lượng lấy từ tài liệu của hãng.

**Bản ghi chỉ đọc.** Dải thông báo ở đầu form: "Bản ghi đã <trạng thái>, không sửa được. <Hành động tạo phiên bản mới>."

**Lưới định mức.** Hàng nhóm theo bước có nền nhấn nhẹ và tổng chi phí của bước ở cuối hàng. Cột số căn phải, phông số đơn cách của Desk. Ô sửa được có viền khi đưa chuột tới; ô chỉ đọc không có viền. **[1.1]** Cột cấp phát sinh là ô chọn; ô "nhân k" là ô đánh dấu, vô hiệu ở dòng không phải Theo kết quả loại thuốc, vật tư. Hàng khoản mục bắt buộc chưa có lượng có nền nhấn nhẹ và nhãn `yellow` "Chưa có lượng".

**Khối "k được tính thế nào" [1.1].** Một hàng năm ô số (kết quả trả, nội kiểm, chuẩn máy, chạy lại, ngoại kiểm), tiếp theo là tỷ lệ hao hụt và giá trị k với 6 chữ số thập phân. Ô nào lấy từ kế hoạch thay cho số thực tế thì mang nhãn `yellow` "Ước tính từ kế hoạch". Khối chỉ đọc; không có nút sửa.

**Nhãn cấp phát sinh [1.1].** Chữ thường, không màu: Theo kết quả, Theo ống mẫu, Theo mẻ, Theo ngày-máy, Theo kỳ. Ở bảng giải trình, mẫu số đứng ngay sau nhãn, ví dụ "Theo mẻ · chia 40".

**Kết quả thử [1.1].** Trang phân tích độ nhạy có dải thông báo cố định "Kết quả thử, không lưu" ở đầu trang; cột giá thành thử dùng nền nhấn nhẹ để khác cột giá thành gốc.

**Nút và menu [1.2].** Mỗi trang nhiều nhất một nút chính (kiểu nút chính của Desk), chọn theo trạng thái bản ghi. Nút từ chối là nút thường, đứng cạnh nút chính. Mọi hành động phụ nằm trong menu ⋯ của trang; không tạo nhóm nút thả xuống ở thanh đầu trang. Nút "Thao tác" của workflow hiện ở dạng nút thường khi trang đã có nút chính. Dùng `normcore.ui.actions(page, {primary, keep, workflow})`.

**Thanh chuỗi 4 bước [1.2].** Bốn ô ngang (xếp dọc ở bề ngang hẹp): Quy trình, Định mức, Giá thành, Giá duyệt. Bước xong: dấu ✓, nhãn trạng thái, ngày, lối "Mở". Bước chưa xong đầu tiên: viền đậm màu chữ chính. Bước không có quyền đọc: "Không có quyền xem". Bản gọn một hàng dùng ở trang tùy biến. Dùng `normcore.chain.bar_html` hoặc `normcore.ui.chain(frm, service, here)`.

**Khối "Việc tiếp theo" [1.2].** Nền nhấn nhẹ, nhãn nhỏ "Việc tiếp theo", một câu, nhiều nhất một nút chính, tùy chọn một dòng gợi ý. Đặt ngay dưới thanh chuỗi hoặc ở đầu form. Dùng `normcore.ui.next(frm, {what, label, run, hint})`.

**Gợi ý dưới trường [1.2].** Một dòng, tối đa hai câu ngắn, màu `--text-muted`. Viết bằng lời của khoa phòng; không ký hiệu công thức, không mã yêu cầu. Dùng `normcore.ui.hints(frm, {fieldname: text})`.

**Nhãn trạng thái ngắn [1.2].** Nhãn 1 đến 3 từ và không xuống dòng; câu giải thích là chữ thường bên dưới nhãn.

**Cột tùy chọn và khối thu gọn [1.2].** Bảng lớn mặc định cột thiết yếu; menu "Cột" bật cột phụ và nhớ lựa chọn trong `localStorage`. Bộ lọc phụ và khối ít dùng nằm trong `<details>` mặc định đóng, nhãn ghi số mục đang ẩn hoặc số bộ lọc đang áp.

**Tên trước, mã sau [1.2].** Ở mọi bảng và tiêu đề tự dựng: tên bằng chữ thường, mã nhỏ và mờ ở dòng dưới hoặc phía sau. Mã băm, mã kỹ thuật chỉ hiện ở dòng gợi ý.

**Trạng thái của mọi thành phần tương tác:** thường, đưa chuột tới, đang chọn bằng bàn phím (có viền focus nhìn thấy), vô hiệu, đang tải.

## 4. Quy tắc tiếp cận

- Mọi thao tác trên các trang tùy biến làm được bằng bàn phím: Tab để di chuyển, Enter để mở sửa, Esc để hủy.
- Tương phản chữ trên nền tối thiểu 4,5:1 [NFR-USE-004].
- Màu không phải kênh duy nhất: mọi nhãn màu đều có chữ.
- Vùng chạm trên phiếu bấm giờ tối thiểu 44 px [NFR-USE-003].
- **[1.2]** Thành phần tự dựng dùng phần tử gốc của trình duyệt (`button`, `a`, `details`/`summary`) để thao tác được bằng bàn phím; viền focus 2 px màu chữ chính.
- **[1.2]** Đo tương phản bằng máy ở cả giao diện sáng và tối sau mỗi lần sửa kiểu; số đo bản 1.2 ở `docs/ux-1.2/ra-soat-giao-dien.md`.

## 5. Câu chữ

- Số: `1.234.567`; tiền: thêm ` đ`; ngày: `dd/mm/yyyy` [NFR-LOC-001].
- **[1.1]** Hệ số k hiển thị 6 chữ số thập phân (`1,108247`); đơn giá một đơn vị định mức hiển thị 4 chữ số thập phân khi có phần lẻ.
- Nút: động từ ngắn. Hộp xác nhận: nêu hệ quả ("Sau khi ban hành, nội dung phiên bản này không sửa được.").
- Lỗi kiểm tra: liệt kê từng lỗi, mỗi lỗi một dòng, có liên kết tới bước hoặc dòng sai.
- Trạng thái trống: một câu nói màn hình này dùng để làm gì và một nút hành động đầu tiên.
- **[1.2]** Chuỗi nguồn viết tiếng Anh trong `__()`, bản tiếng Việt ở `normcore/translations/vi.d/`. Câu chữ hiển thị không chứa mã yêu cầu (FR-…), ký hiệu công thức hay mã băm.
- **[1.2]** Nhãn nút phủ định ghi rõ hành động ("Từ chối"), không dùng "Bỏ" cho việc từ chối một bản ghi.

## 6. Nên và không nên

| Nên | Không nên |
| :-- | :-- |
| Dùng form, list, report chuẩn khi đủ dùng | Viết trang tùy biến cho việc form chuẩn làm được |
| Dùng indicator và hộp thoại của Desk | Tự tạo kiểu nhãn, kiểu hộp thoại mới |
| Hiển thị nguồn của mọi con số | Hiển thị tổng mà không có đường xuống chi tiết |
| Phân biệt rõ đề xuất của AI | Trộn nội dung AI chưa duyệt với nội dung đã duyệt |
| **[1.1]** Ghi rõ số nào là ước tính từ kế hoạch | Hiển thị số ước tính giống số thực tế |
| **[1.2]** Một nút chính theo trạng thái, phần còn lại vào menu ⋯ | Xếp nhiều nút ngang hàng ở đầu trang |
| **[1.2]** Hiện bước của chuỗi và nút đi tiếp | Để người dùng tự tìm màn hình kế tiếp qua thanh bên |
| **[1.2]** Ẩn bớt bằng khối thu gọn, cột tùy chọn | Bỏ hẳn thông tin, hoặc hiện tất cả cùng lúc |
| **[1.2]** Tên trước, mã sau | Chỉ hiện mã bản ghi |

## 7. Tham chiếu nhanh cho người viết mã giao diện

1. Trang tùy biến: Desk Page, Vue 3, gọi `frappe.call` tới API whitelisted; không ghi thẳng DocType từ trình duyệt.
2. Màu và khoảng cách: chỉ biến CSS của Desk.
3. Nhãn trạng thái: bảng ở mục 3.
4. Mọi chuỗi hiển thị bọc bằng hàm dịch `__()` và có bản tiếng Việt.
5. Kiểm tra trên màn hình 1366 × 768 và máy tính bảng 768 px bề ngang.
6. **[1.2]** Kiểu dùng chung ở `normcore/public/css/normcore.css` (nạp qua `app_include_css`); hàm dùng chung ở `nc_chain_bar.js`, `nc_ui.js`; quy ước nút của từng form ở `nc_form_actions.js` (nạp qua `hook_registry/UX-12.json`). Form mới thêm một khối `frappe.ui.form.on` vào `nc_form_actions.js`, không tự thêm nút chính thứ hai.
7. **[1.2]** Không sửa DocType, API, workflow để phục vụ trình bày; nếu giao diện cần dữ liệu mới thì viết AMD riêng.
