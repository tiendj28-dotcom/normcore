# NORM-115 — Thiết kế giao diện (sửa bề mặt `/nc` theo phiếu AMD-NORM115-01)

Nền: `docs/features/NORM-114/ui-design.md` (khung, bảng màu, `NcState`, 61 màn hình) vẫn áp; tệp này chỉ ghi phần **đổi hoặc thêm**. Thiết kế kỹ thuật: `technical-design.md` (TD). Loại hiện thực: trang web Vue 3 trong `/nc` (AMD-NORM114-01), trừ mục 4 (trang Desk sẵn có). Câu chữ tiếng Việt theo `design.md` mục 5; viết đủ "định mức kinh tế kỹ thuật" ở tiêu đề màn hình định mức; chuỗi qua `__()`, bản dịch `vi.d/NORM-115.csv`.

## 1. Nguyên tắc chung của đợt sửa

1. **Mọi hành động không đảo ngược hoặc chuyển trạng thái đi qua hộp xác nhận** (`ux-foundations.md` A5): Gửi duyệt, Đồng ý, Thông qua, Ban hành, Từ chối, Thu hồi, Xác nhận chuyên môn, Khóa bộ định mức, Chạy tính giá, Khóa lần tính, Phê duyệt giá.
2. **Tên trước, mã sau**: "Thay băng vết thương ≤ 15 cm · `QT-AB-NGO-THAYBANG-v2`" (mã cỡ 12px, màu `--mut`).
3. **Không bắt gõ mã**: mọi ô chọn bản ghi là `NcPicker`.
4. **Lỗi và kết quả nằm cạnh chỗ vừa bấm**: lỗi của thanh hành động hiện ngay trên thanh đó (`.note.e`, `role="alert"`), mỗi lỗi một dòng; trang cuộn tới vùng lỗi.
5. **Không tải lại cả trang** sau khi lưu: cập nhật phần vừa đổi từ dữ liệu API trả, giữ vị trí cuộn và tiêu điểm.
6. **Không số tiền tính ở client** (chênh lệch, cơ cấu, tổng tạm tính lấy từ API; TD 4.5).

## 2. Thành phần dùng chung (mới hoặc sửa)

### 2.1 Thanh trên và menu con (T8, G23)

- Persona có `subnav` (hiện chỉ `tc`): mục menu chính "Đầu vào", "Tính giá", "Đối soát", "So sánh và giá" mở một **thanh mục con** ngay dưới thanh trên (nền `--bar-2`, cao 40px), các mục con là liên kết `#<mã>`, mục đang mở gạch dưới `--acc`, `aria-current="page"`. Mục chính "Hôm nay" giữ như cũ.
- Dưới 768px: menu chính thu vào nút "Menu" (biểu tượng ba gạch + chữ), mở danh sách dọc; thanh mục con thành ô chọn.

### 2.2 `NcName`

Thuộc tính `name`, `code`, `sub` (khoa, phiên bản). Hiện `<strong>name</strong> <small class="mut">code</small>`; không có `name` thì hiện `code`. Dùng ở tiêu đề, cột "Quy trình", "Dịch vụ", "Bộ định mức", "Phiếu", "Khoa", "Lần tính".

### 2.3 `NcPicker` (C2)

Ô nhập có nhãn, gõ ≥ 1 ký tự thì tìm theo tên hoặc mã (300 ms), danh sách 20 dòng dạng `NcName`, phím ↑ ↓ Enter Esc, `role="combobox"`/`listbox`. Giá trị ra là mã. Có nút xóa chọn. Ô rỗng: "Gõ tên hoặc mã để tìm". Không kết quả: "Không thấy. Kiểm tra chính tả hoặc bộ lọc khoa".

### 2.4 `NcConfirm` (G2, G14, G21, G32, G33, G36, G43, C6)

Bố cục (dựa `NcDialog`: bẫy tiêu điểm, Esc đóng, nút chính bên phải):

```
┌ <Tiêu đề hành động, ví dụ "Gửi trưởng khoa duyệt"> ──────────┐
│ <NcName đối tượng>  · Khoa <tên> · Phiên bản <n>             │
│ <Câu hậu quả: điều gì xảy ra, ai xử lý tiếp, có đảo ngược không>│
│ [vàng] Cảnh báo (<số>): • 3 phần văn bản còn trống …         │
│ [ô ý kiến / lý do / kết luận / số quyết định nếu có]          │
│ [lỗi server nếu có]                                          │
│                                     [Hủy]  [<Hành động>]     │
└──────────────────────────────────────────────────────────────┘
```

| Hành động | Câu hậu quả | Trường | Nút chính bật khi |
| :-- | :-- | :-- | :-- |
| Gửi trưởng khoa | "Quy trình chuyển sang Chờ trưởng khoa duyệt. Bạn không sửa được cho tới khi được trả lại." | — | luôn (lỗi đã chặn trước) |
| Đồng ý (trưởng khoa) | "Quy trình chuyển sang hội đồng chuyên môn thẩm định." | Ý kiến (tùy chọn) | luôn |
| Thông qua (thư ký) | "Quy trình chuyển sang Chờ ban hành." | Kết luận thẩm định (bắt buộc) | có kết luận |
| Ban hành | "Quy trình có hiệu lực từ ngày đã nhập; bản đang hiệu lực (nếu có) bị thay thế." | Số quyết định, Ngày hiệu lực (bắt buộc, như cũ) | đủ hai trường |
| Từ chối (mọi cấp) | "Quy trình trả về người soạn ở trạng thái Nháp và phải duyệt lại từ trưởng khoa." | Lý do (bắt buộc, như cũ) | có lý do |
| Thu hồi | "Quy trình hết hiệu lực; không dùng cho định mức mới." | Lý do (bắt buộc, như cũ) | có lý do |
| Xác nhận chuyên môn | "Bộ định mức chuyển cho Tài chính khóa. Khoa không sửa được nữa." | — + cảnh báo G34 | luôn |
| Khóa bộ định mức | "Bộ định mức được khóa để tính giá. Sau khi khóa không sửa được; muốn đổi phải tạo phiên bản mới." | — + cảnh báo G34 | luôn |
| Chạy tính giá | "Tính lại giá cho <n> dịch vụ trong phạm vi lần tính. Kết quả cũ của lần này bị thay." | — | luôn |
| Khóa lần tính | "Số liệu được chụp lại và khóa. Sau khi khóa không chạy lại, không sửa được." | — | luôn |

Sau khi hộp đóng thành công: thông báo ghi mã bản ghi ("Đã gửi trưởng khoa: Thay băng … · QT-…"); danh sách chỉ làm mới **sau** khi hộp đóng, dòng vừa xử lý mờ dần 300 ms rồi mới rút (G32: không để nút của dòng kế tiếp trượt vào đúng chỗ vừa bấm trong lúc hộp còn mở).

### 2.5 Danh sách: lọc, sắp xếp, phân trang (C10, L2)

Thanh trên bảng: ô tìm, ô lọc theo cột trạng thái/khoa (ô chọn), mặc định lọc khoa của người dùng khi DocType có `department`. Bấm tiêu đề cột để sắp xếp (mũi tên, `aria-sort`). Chân bảng `NcPager`: "Dòng 1–50 trên 1.234 · ‹ Trước · Sau ›", 50 dòng một trang, gọi server với `limit_start`, không tải hết về client.

### 2.6 Từ ngữ (C12)

| Không dùng | Dùng |
| :-- | :-- |
| server, máy chủ (trong thông báo cho người dùng) | (bỏ; nói việc: "Chưa lưu được, thử lại") |
| Desk, Mở trên Desk | Trang quản trị, "Mở trên trang quản trị" |
| SCR-DSK-xxx, `#bs.viec` (mã màn hình) | tên màn hình |
| Kiểm ảnh chụp | Kiểm tra số liệu đã khóa |
| Phương sai | Chênh lệch |
| NC Clinician, NC Finance… | Bác sĩ soạn, Tài chính kế toán… (nhãn persona) |
| LABOR, DRUG_SUPPLY, UTILITY, MANAGEMENT, LABOR_MIN, DIRECT_COST, VOLUME | nhãn tiếng Việt từ API (TD 4.5) |

### 2.7 Thông báo nổi và màn hình hẹp (G47, G23)

- Thông báo nổi tắt ngay khi đổi hash; nội dung luôn có tên hoặc mã bản ghi.
- < 768px: bảng cuộn ngang trong `.tw`, cột đầu `position: sticky; left: 0`; bộ lọc khoa 16 nút thành một ô chọn; thanh hành động xếp dọc, nút chính trên cùng, rộng 100%.

## 3. Màn hình đổi

### 3.1 Trình soạn `#bs.soan/<tên>` (G1, G2, G4, G5, G6, G7, G9, G39, G41, L3, L8)

Từ trên xuống:

1. Dải tiêu đề: `NcName` (tên dịch vụ, mã quy trình), khoa, phiên bản, nhãn trạng thái.
2. **Khung "Bị trả lại"** (khi `last_return` có và trạng thái là Nháp): `.note.w`, tiêu đề "Bị trả lại ở cấp <trưởng khoa | hội đồng | giám đốc>", dòng "<Họ tên> · <dd/mm/yyyy hh:mm>", lý do nguyên văn; liên kết "Xem các lần trả lại trước (<n>)" mở danh sách `returns`.
3. Các phần văn bản: chế độ xem hiện `sections_html` (đã làm sạch); bấm "Sửa" mở `textarea` chữ thuần; phần có HTML thêm ghi chú nhỏ (ASM-11). Nút "Lưu các phần" lưu tại chỗ, thông báo "Đã lưu các phần" cạnh nút.
4. Bảng bước: nhóm theo giai đoạn (Chuẩn bị, Thực hiện, Kết thúc; tiêu đề nhóm), trong nhóm theo thứ tự bước. Mỗi dòng: mã bước nhỏ, tên, mô tả rút gọn 2 dòng, số dòng nguồn lực ("Chưa có nguồn lực" màu cảnh báo), nút "Sửa", "↑", "↓" (`aria-label` "Đưa bước S002 lên"), "Xóa". Sửa mở hàng thành form.
5. Form thêm/sửa bước: lưới `.form-grid`; Giai đoạn (ô chọn), Tên bước `*` (rộng hết hàng), Mô tả `*` (`textarea` 4 dòng, rộng hết hàng). Câu "Còn thiếu: tên bước" cạnh nút "Thêm bước" khi nút tắt.
6. Thanh hành động: câu trạng thái + nút chính "Gửi trưởng khoa". Bấm: gọi `get_submit_check`; có lỗi → khối lỗi ngay trên thanh, mỗi lỗi một dòng, trang cuộn tới; không lỗi → `NcConfirm` (mục 2.4) liệt kê cảnh báo.
- Không tham số (L8): tiêu đề "Trình soạn quy trình", danh sách "Bản nháp của tôi" (`NcName`, khoa, sửa lần cuối) và câu "Chọn một bản nháp để soạn, hoặc tạo mới ở Soạn quy trình mới"; không có thanh hành động.

### 3.2 Soạn mới `#bs.moi/<dịch vụ>` và Danh sách quy trình `#bs.ds`, `#gd.ds` (L7, G8, G37, G41, C2, C3)

- `bs.moi`: Dịch vụ (`NcPicker`, điền sẵn từ hash), Khoa (ô chọn khoa của người dùng; một khoa thì điền sẵn), Yêu cầu của bác sĩ (`textarea`). "Còn thiếu: …" chỉ nêu ô thật sự trống.
- `bs.ds`: tab "Tất cả · Nháp · Bị trả lại · Đang duyệt · Đã ban hành · Đã thu hồi" (tab "Bị trả lại" = Nháp có `last_return`, nhãn `.tag e` "Bị trả lại").
- `gd.ds`: thêm cột "Số quyết định", "Ngày hiệu lực"; bộ lọc đủ các trạng thái luồng.

### 3.3 Hàng chờ duyệt `#tk.duyet`, `#gd.qd` và màn xem `#tk.xem/<tên>` (G12, G14, G24, G35, G36, G38, G42, G43)

- Cột: Quy trình (`NcName`, không lặp " · v1"), Khoa, Đến từ (ngày), Trạng thái, Thao tác. Dòng gửi lại có nhãn `.tag w` "Gửi lại lần <n>" và dòng phụ "Lần trước bị trả ở cấp <…>: <lý do>".
- Thao tác: "Xem" mở `#tk.xem/<tên>`; nút chính (Đồng ý / Ban hành) và "Từ chối" đều mở `NcConfirm`; khoảng cách giữa nút 8px.
- `#tk.xem/<tên>` (mới, dùng cho mọi cấp, `ReviewView.vue`): phần văn bản và bước chỉ đọc như 3.1; cột phải: khung lần gửi (lần n, lý do trả lại lần trước), cảnh báo nội dung (từ `get_submit_check.warnings`), ý kiến hội đồng; thanh hành động theo `get_review.actions`.

### 3.4 Thẩm định `#hd.td` (G13, G32; Đợt 3: T3)

- Tiêu đề "Hội đồng chuyên môn · Thẩm định"; dải tiêu đề ghi "Thư ký đang giữ việc kết luận: <Họ tên>". NC Admin thấy thêm liên kết "Đổi thư ký" → `#qt.ts`.
- Bảng từ `council_queue`: Quy trình, Khoa, Đến từ, số ý kiến, nhãn gửi lại. Thành viên: nút "Xem và ghi ý kiến" (mở `#tk.xem/<tên>`, khối ý kiến chung qua `add_review_comment`). Thư ký: thêm "Thông qua" (hộp có Kết luận bắt buộc), "Từ chối".
- Rỗng: "Không có quy trình nào chờ hội đồng thẩm định."

### 3.5 So sánh phiên bản `#tk.ss` (L1, C2)

Hai `NcPicker` (quy trình, phiên bản gốc, phiên bản so). Tóm tắt ba dòng: "Phần: thêm x, bỏ y, sửa z", "Bước: …", "Nguồn lực: …"; dưới là danh sách chỗ khác nhau (khối trước/sau `.df` của NORM-114). Không in đối tượng thô.

### 3.6 Định mức `#tk.dm`, `#xn.dm`, `#tc.kh` (G33, G34, G38, L9, C4, C5, T12)

- Tiêu đề: "Bộ định mức kinh tế kỹ thuật · <tên dịch vụ>" + mã nhỏ.
- Cột đơn giá ghi đơn vị: "63.381 đ/giờ", "950.000 đ ÷ 400 lần dùng"; dòng thiếu giá: "Chưa có đơn giá" (`--warn`). Câu dưới tổng: "Chưa gồm <n> dòng thiếu đơn giá". `xn.dm` thêm "Hệ số k: 1,108247" (từ API).
- Xác nhận dòng: ô chọn đầu dòng + "Xác nhận các dòng đã chọn", "Xác nhận tất cả"; câu thanh dưới "Còn <n> dòng chưa xác nhận" hoặc "Đã xác nhận chuyên môn — chờ Tài chính khóa" (theo trạng thái thật).
- Xác nhận chuyên môn, Khóa, Trả lại: qua `NcConfirm` kèm cảnh báo G34.

### 3.7 Phiếu bấm giờ `#dd.phieu/<tên>` (G15, G17, L12, C8)

Bố cục máy tính bảng (1024 × 768): một bước một thẻ lớn; đồng hồ to tách khỏi ô nhập; nút "Bắt đầu/Dừng", "Ghi ca", "Bước kế ›" cao ≥ 48px, nền đặc. Ô "Chức danh" là ô chọn điền sẵn chức danh của bước (`job_title_options`, nhãn là tên); bước chưa khai nhân lực hiện "Chưa khai nhân lực" và ô chọn lấy `all_job_titles`. Số phút dấu phẩy ("0,13"). Dưới phiếu: "Các ca đã ghi" (bước, chức danh, số người, phút, nút Sửa). Không hiện dòng 0 người 0 phút.

### 3.8 Các lần tính giá `#tc.tg.kq/<mã>` (L11, G18, G19, G20, G21, T11)

Hai cột: trái danh sách lần tính (cuộn riêng, cao bằng khung nhìn; mỗi dòng: tên, mã, ngày tạo, người tạo, trạng thái; không dấu chấm đầu dòng); phải kết quả + thanh nút ngay trên kết quả. Chọn lần tính đổi hash. Nút: "Chạy tính giá", "Khóa lần tính" (qua `NcConfirm`), "Kiểm tra số liệu đã khóa" (tắt khi chưa khóa, `title` nêu lý do), "Nhân bản" (hỏi tên mới). Nhãn "Cảnh báo" ở cột tình trạng là nút, mở danh sách cảnh báo của dịch vụ.

### 3.9 Giải trình `#tc.tg.gt`, `#tk.gt`, `#ks.gt` và Phương án giá `#tc.gia.pa`, `#tk.pa`, `#gd.pa` (L4, L6, G44, G45)

- Giải trình: "Cơ cấu giá thành" có thêm dòng "Chi phí phân bổ", dòng tổng "Giá thành toàn bộ · 100%". "Chi phí trực tiếp theo bước": mỗi nhóm thành phần mở ra các bước (tên bước + mã nhỏ), mỗi bước mở ra dòng. Bảng phân bổ dùng `component_label`, `basis_label`.
- Phương án giá: bộ lọc trạng thái (mặc định "Chờ phê duyệt" ở `gd.pa`, "Chờ khoa xác nhận" ở `tk.pa`, "Tất cả" ở `tc.gia.pa`). Bảng thêm cột "Chênh với giá thành" ("−42 đ · −0,05%"). Nhãn dưới giá thành: `below_cost_reason="rounding"` → `.tag w` "Dưới giá thành do làm tròn (−42 đ)"; `"price"` → `.tag e` "Dưới giá thành". Cả hai vẫn cần ô "Tôi đã xem dòng này" trước Phê duyệt. "Cần căn cứ" là nút mở khung căn cứ của dòng. Thanh dưới ghi việc kế tiếp theo trạng thái ("Chờ Giám đốc phê duyệt", "Chờ trưởng khoa <khoa> xác nhận"). `tc.gia.pa` có nút "Tạo phương án giá" (chọn lần tính đã khóa bằng `NcPicker`).

### 3.10 Nhật ký `#ks.nk` (L2, G10, C2)

Thanh lọc: Người dùng (`NcPicker` User), Loại bản ghi (ô chọn DocType NC có nhãn tiếng Việt), Từ ngày, Đến ngày. Bảng: Thời điểm, Người (họ tên), Sự kiện (`event_label`), Bản ghi (`NcName`), Chuyển (trạng thái), Ghi chú (`detail`). Mặc định mới nhất trước; `NcPager` 50 dòng, tổng số từ `count_events`.

### 3.11 Hôm nay `#tc.nay`, Toàn viện `#gd.tq`, Dịch vụ của khoa `#bs.viec`, Bàn so sánh giá `#tc.gia.ss` (C7, C9, C11, L5, G23)

- `tc.nay`: chỉ việc của vai đang mở; mỗi dòng việc là liên kết tới màn hình `/nc`.
- `bs.viec`: cột "Tiến độ" là `NcChain` ba chặng Quy trình → Định mức → Giá (chấm xanh xong, viền đang làm, xám chưa có), thay cột "Tình trạng chuỗi".
- `gd.tq`: khối số theo mức (gồm "Đã duyệt giá" đếm đúng, nhãn "Giả định — chờ xác nhận" giữ); bảng phễu theo khoa (hàng = khoa, cột = mức, ô = số dịch vụ); bộ lọc khoa là ô chọn.
- `tc.gia.ss`: cột Nhận xét là thanh thấp nhất – trung vị – cao nhất có mốc "Giá viện", kèm câu ("Cao hơn trung vị 46,1%"); khi 0 cơ sở: "Chưa có giá tham chiếu cùng loại giá trong 24 tháng".

### 3.12 Danh mục, tham số, chọn vai (L10, T12, C13)

- `nl.mh` thêm cột "Đơn giá hiệu lực"; `nl.tb` thêm "Đơn giá tham khảo"; `vb.dm` thêm "Mã dịch vụ", cột Chuyên khoa hiện tên.
- `qt.ts`: mỗi tham số một dòng: nhãn tiếng Việt, mô tả, giá trị kèm đơn vị; bỏ "FR-ADM-003".
- `#chon`: mỗi vai một thẻ, chỉ vai người dùng có.

## 4. Trang Desk sửa (G27–G30, G49)

| Mã | Chỗ | Thay đổi |
| :-- | :-- | :-- |
| G27 | Ô Tìm của Desk | Gõ mã hoặc tên quy trình, dịch vụ, bộ định mức ra kết quả; kiểm với `QT-THU-F002-B-K01-v1` |
| G28 | `procedure-editor`, menu "Thao tác khác" | Đóng khi bấm ra ngoài, khi Esc, khi đổi tuyến |
| G29 | như trên | Bỏ mục "Tạo quy trình"; người dùng tạo qua "Soạn quy trình mới" |
| G30 | Trình hướng dẫn soạn quy trình | Ô chọn dịch vụ, khoa không có mục "Tạo …", "Tìm Kiếm Nâng Cao" |
| G49 | Trình hướng dẫn, bước Nguồn | Một danh sách nguồn: mỗi dòng văn bản, quy trình số, trạng thái hiệu lực, dấu "Sẽ dùng"; bảng rỗng thì ẩn, thay bằng câu "Chưa có mục hướng dẫn nào đã xác nhận" |

Giữ bảng màu, thành phần Desk theo `design.md` bản 1.2.

## 5. Đợt 3 (chờ Q1)

Thiết kế chi tiết màn hình của T15, T1, T2, G40, T7, T3, T6, T4, T5, T10, T9, G11 làm khi Q1 đã chốt: BA bổ sung mục 5 của tệp này trước khi Dev làm T40 (theo bố cục của trình soạn Desk, dùng lại `NcConfirm`, `NcPicker`, `NcName`). Hướng đã định: trình hướng dẫn AI 3 bước (Nguồn, Yêu cầu, Soạn) mở dạng khung phải trong `#bs.moi`; thẻ bước do AI đề xuất viền đứt `.sp.ai` với nút Chấp nhận, Sửa, Bỏ; chuông thông báo ở thanh trên bên phải, số chưa đọc.

## 6. Kiểm

- 1366 × 768 không cuộn ngang ở khung chính; 1024 × 768 cho phiếu bấm giờ; 500px cho `tk.dm`, `tc.gia.ss`, `gd.tq` (G23).
- Bàn phím: mọi hộp `NcConfirm` bẫy tiêu điểm, Esc đóng, Enter ở nút chính chỉ khi hợp lệ; `NcPicker` dùng phím mũi tên; nút ↑ ↓ của bước có `aria-label`.
- Tương phản theo bảng màu NORM-114 mục 2; nhãn cảnh báo, lỗi luôn kèm chữ.
- NC Auditor: không thấy nút ghi ở mọi màn hình mới (`ReviewView`, `HdCouncil`, chọn nhiều dòng định mức, Nhân bản, Tạo phương án).
- Trạng thái của mỗi màn hình mới theo `NcState` (đang tải dạng khung giữ bố cục — G25, rỗng, lỗi, không có quyền, chỉ đọc).
