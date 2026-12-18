# AMD-QTKT-01: AI soạn quy trình theo đúng văn bản Hướng dẫn QTKT của Bộ Y tế

Mã đặt theo quy tắc tránh conflict (tiền tố việc).

**Yêu cầu của chủ dự án (17/12/2026):** khi AI soạn quy trình kỹ thuật, bản nháp phải theo đúng khung **và nội dung** của văn bản "Hướng dẫn quy trình kỹ thuật" do Bộ Y tế ban hành cho kỹ thuật đó.

Ví dụ: soạn "Chọc rửa màng phổi dưới hướng dẫn của siêu âm" thì các phần Đại cương, Chỉ định, Chống chỉ định, Thận trọng, Chuẩn bị, các bước, Theo dõi và xử trí tai biến lấy từ quy trình số 7 của "HD QTKT Hô hấp – Tập 1.1" (QĐ 3375/QĐ-BYT). AI không tự viết.

**Trạng thái:** Đã duyệt (18/12/2026) theo đề xuất: TBD-22 chốt chỉ dựng khung khi không có văn bản của Bộ, thí điểm chương 1 Thần kinh (QĐ 2480 đến 2483/QĐ-BYT). Còn mở: TBD-21.

## Căn cứ đã kiểm

**1. Hai tập đã đọc toàn văn**

| Tập | Số trang | Số quy trình |
|---|---|---|
| HD QTKT Tạo hình và Thẩm mỹ – Tập 2 (bản đăng trên kcb.vn ngày 05/10/2026) | 242 | 71 |
| HD QTKT Hô hấp – Tập 1.1 | 524 | 97 |

**2. Cả hai tập dùng chung khung sau.** Ở Hô hấp, cả 97/97 quy trình đều có đủ 7 phần lớn.

```
<STT>. <TÊN KỸ THUẬT IN HOA>
1. ĐẠI CƯƠNG
2. CHỈ ĐỊNH
3. CHỐNG CHỈ ĐỊNH
4. THẬN TRỌNG
5. CHUẨN BỊ        5.1 Người thực hiện · 5.2 Thuốc (a, b, c…) · 5.3 Vật tư / Thiết bị y tế · 5.4 Người bệnh
                   5.5 Hồ sơ bệnh án · 5.6 Thời gian thực hiện · 5.7 Địa điểm · 5.8 Kiểm tra hồ sơ và người bệnh
6. TIẾN HÀNH QUY TRÌNH KỸ THUẬT (Vô cảm nếu có) · 6.1 Bước 1 … · bước cuối "Kết thúc quy trình/kỹ thuật"
7. THEO DÕI VÀ XỬ TRÍ TAI BIẾN   7.1 Tai biến trong khi thực hiện · 7.2 Tai biến sau khi thực hiện · (7.3 Biến chứng muộn)
TÀI LIỆU THAM KHẢO
```

**3. Mục con và tên phần khác nhau giữa các tập, và cả trong cùng một tập.**
- Tạo hình có 9 mục 5.x, tách riêng Vật tư và Trang thiết bị.
- Hô hấp có 8 mục 5.x, gộp vật tư vào "Thiết bị y tế".
- Tên phần 6 có 4 cách viết: "Tiến hành QTKT", "Các bước tiến hành"…

**4. Danh mục 120 quyết định QTKT còn hiệu lực:** `docs/data/qtkt-byt-danh-muc.csv` và `.md`, nguồn là Sở Y tế TP.HCM, cập nhật 12/11/2026.
- 60 QĐ thuộc loạt mới 2025–2026 ("Tài liệu chuyên môn … Tập x"), bám theo chương của TT 23/2024.
- Có 25/30 chương của QĐ 2538 có loạt mới.
- Chưa có loạt mới: chương 4, 12, 15, 21, 22.

## Vấn đề

**V1. Bộ tách mục sai với văn bản thật.** Đây là lỗi so với FR-LIB-003 hiện hành: "mỗi quy trình trong văn bản là một mục cấp 1". Chạy `normcore/library/sections.py` trên hai tập cho kết quả:

| Tập | Số quy trình thật | Bộ tách cho ra | Mục lặp nhiều nhất |
|---|---|---|---|
| Hô hấp 1.1 | 97 | 873 mục | 97 × "ĐẠI CƯƠNG", 97 × "CHỈ ĐỊNH", … |
| Tạo hình 2 | 71 | 621 mục | |

Có hai nguyên nhân:
- Luật nhận tiêu đề "số + chữ in hoa" bắt nhầm cả "1. ĐẠI CƯƠNG" … "7. THEO DÕI…", nên mỗi quy trình bị cắt thành 7–8 mảnh.
- Từng dòng mục lục ("1. CHỌC DÒ DỊCH MÀNG PHỔI ……… 9") bị coi là một quy trình.

Hậu quả: dịch vụ chỉ ánh xạ được tới mảnh chứa tên quy trình. AI không nhận được nội dung chuyên môn của Bộ.

**V2. Mẫu lệnh `DRAFT_PROCEDURE-v2` để AI tự viết văn bản tự do.**
- Mẫu lệnh không nêu khung của Bộ và không bắt giữ nguyên văn.
- FR-AI-005 chỉ bắt *đoạn trích* có trong nguồn, không bắt *nội dung phần* trùng nguồn.
- Thử ngày 17/12/2026 với dịch vụ 1.7: AI trả bản nháp do AI tự soạn (nhật ký `AIL-00001`).

**V3. Không có văn bản nào để dùng.**
- Thư viện trên local và production chưa có văn bản QTKT nào.
- REF-05 chỉ ghi chung "các quyết định HD QTKT theo chuyên khoa". Không có danh mục tập nào ứng với chương nào.

**V4. Tên kỹ thuật lệch giữa các văn bản.**
- Tập loạt mới đặt tên theo TT 23/2024. Danh mục đã nạp là QĐ 2538.
- Ví dụ: tập Hô hấp có "Chọc rửa màng phổi dưới hướng dẫn của siêu âm". QĐ 2538 chỉ có **3.55 "Chọc rửa màng phổi"**.
- Vì vậy khớp theo mã gần như không bao giờ xảy ra, chỉ khớp được theo tên.

## Phương án

### 1. Tách văn bản QTKT đúng từng quy trình (sửa lỗi V1, FR-LIB-003; thêm FR-LIB-014)

Luật tách, chỉ áp cho văn bản loại "Hướng dẫn QTKT":

1. **Đầu một quy trình** là dòng `<số>. <TÊN IN HOA>`, và trong vài dòng ngay sau có dòng `1. ĐẠI CƯƠNG`.
   - Tên quy trình có thể kéo dài 2–3 dòng in hoa, phải ghép lại thành một.
   - Dòng tên kết thúc bằng dấu chấm dẫn và số trang (`……… 9`) là **mục lục**, phải bỏ qua.
2. **Các dòng `1.`–`7.` bên trong một quy trình** là phần của quy trình đó, không mở quy trình mới. Tên phần nhận theo từ khóa, chấp nhận các cách viết khác nhau:

   | Phần | Từ khóa nhận dạng |
   |---|---|
   | 1 | ĐẠI CƯƠNG |
   | 2 | CHỈ ĐỊNH |
   | 3 | CHỐNG CHỈ ĐỊNH |
   | 4 | THẬN TRỌNG |
   | 5 | CHUẨN BỊ |
   | 6 | TIẾN HÀNH (… QTKT / QUY TRÌNH KỸ THUẬT / KĨ THUẬT), CÁC BƯỚC TIẾN HÀNH |
   | 7 | THEO DÕI (… VÀ XỬ TRÍ / NGUYÊN TẮC XỬ LÝ) TAI BIẾN |
   | Tham khảo | TÀI LIỆU THAM KHẢO |

3. **Loại bỏ chữ không thuộc văn bản:**
   - Dòng chữ ký số và mốc thời gian lặp ở mỗi trang (vd `trulv.kcb_…_05/10/2026 08:17:00`).
   - Dòng chỉ có số trang.
4. **Kết quả lưu:**
   - Mỗi quy trình là **một** NC Legal Section:
     - `section_no` = STT trong tập.
     - `heading` = tên kỹ thuật.
     - `plain_text` = toàn văn quy trình.
   - **Mới:** trường `procedure_parts` (JSON) giữ văn bản thuần của từng phần, với các khóa `overview, indications, contraindications, cautions, preparation, steps, monitoring, references`.
   - Mỗi phần là chuỗi con của `plain_text`, nên DI-08 vẫn đúng.
   - Phần không tìm thấy thì để rỗng và ghi vào `missing_parts`, để Document Controller thấy khi rà.
5. **Kiểm thử chấp nhận trên văn bản thật:**
   - Tập Hô hấp 1.1 tách ra đúng 97 mục.
   - Quy trình số 7 có đủ 8 phần (kể cả Tài liệu tham khảo). Phần 5 có đủ 5.1–5.8 kể cả các mục a, b, c của 5.2.
   - Tập Tạo hình 2 tách ra đúng 71 mục.

Văn bản đã lập chỉ mục bằng luật cũ phải lập lại chỉ mục bằng chức năng có sẵn (`normcore.api.library.reindex`); `section_no` giữ nguyên quy tắc. Ánh xạ dịch vụ của các mảnh cũ không còn đúng nên phải xác nhận lại.

### 2. Mẫu lệnh `DRAFT_PROCEDURE-v3`: giữ nguyên văn của Bộ (FR-AI-019, FR-AI-020)

**Đầu vào gửi AI:**
- Như FR-AI-001.
- Mục nguồn của văn bản QTKT gửi theo từng phần (`procedure_parts`), thay vì cả khối `plain_text`.

**Mẫu lệnh bắt AI:**

1. **Chép nguyên văn** phần của Bộ vào ô tương ứng, theo bảng ghép sau:

   | Phần của Bộ | Ô trên app |
   |---|---|
   | 1 | Đại cương |
   | 2 | Chỉ định |
   | 3 | Chống chỉ định |
   | 4 | Thận trọng |
   | 5 | Chuẩn bị, giữ nguyên số mục 5.x và a, b, c |
   | 7 | Theo dõi và xử trí tai biến, giữ 7.x |
   | Tham khảo | Tài liệu tham khảo |

   Quy ước khi chép:
   - Chỉ được chuẩn hóa khoảng trắng và dấu gạch đầu dòng.
   - Không tóm tắt, không viết lại, không thêm ý.
2. **Phần 6 thành các bước:**
   - Mỗi mục `6.n` là một bước. Tên bước lấy theo chữ sau "Bước n:", mô tả là nguyên văn.
   - Dòng "Vô cảm: …" là bước đầu, giai đoạn "Chuẩn bị".
   - Mục "Kết thúc quy trình/kỹ thuật" có giai đoạn "Kết thúc". Các bước còn lại có giai đoạn "Thực hiện".
   - `reference_minutes` chỉ điền khi văn bản ghi thời gian cho riêng bước đó. Thời gian chung (5.6) giữ trong phần Chuẩn bị.
3. **Nguồn lực:**
   - Tách các dòng của 5.1 (nhân lực), 5.2 (thuốc, hóa chất), 5.3 (vật tư, thiết bị) thành dòng nguồn lực. Tên và số lượng lấy đúng chữ của Bộ.
   - Gắn mỗi dòng vào bước nhắc tới nó. Không rõ bước nào thì gắn vào bước đầu của giai đoạn "Thực hiện".
4. **Khác biệt:**
   - Chỉ sửa nội dung ở chỗ yêu cầu của người soạn nói khác Bộ. Chỗ sửa mang `relation` = "Khác biệt" kèm `request_excerpt` (FR-AI-003).
   - Mọi chỗ khác mang `relation` = "Theo hướng dẫn" kèm trích dẫn nguyên văn.
5. **Tài liệu tham khảo:** giữ danh mục của Bộ và thêm dòng căn cứ `<số QĐ> – <tên tập>, quy trình số <STT>`.

**Hệ thống kiểm sau khi AI trả kết quả (FR-AI-020):**
- Với mỗi phần 1–5, 7 và Tham khảo mang nhãn "Theo hướng dẫn", hệ thống so văn bản của phần với phần tương ứng của nguồn, sau khi chuẩn hóa khoảng trắng, dấu gạch đầu dòng và chữ hoa thường.
- Nếu khác, hệ thống tự đổi nhãn phần đó thành "Khác biệt", để trống lý do và ghi vào nhật ký AI.
- Người soạn phải điền lý do hoặc khôi phục nguyên văn trước khi gửi duyệt. Việc chặn gửi duyệt dùng FR-PROC-008 hiện có: trích dẫn "Khác biệt" mà lý do để trống thì không gửi duyệt được.
- Các bước cũng được so theo cách trên với mục `6.n` tương ứng.

**Cài đặt:**
- `DRAFT_PROCEDURE-v3` được cài lười như v2 (`ensure_draft_procedure_v2`): chỉ khi bản đang dùng là v1 hoặc v2 còn đúng mặc định.
- Bản Admin đã sửa không bị ghi đè. Bản cũ được giữ (FR-AI-014).

### 3. Khi không có văn bản của Bộ (FR-AI-021, đề xuất; xem TBD-22)

**Đề xuất của BA:** nếu dịch vụ không có mục QTKT đã xác nhận và còn hiệu lực, thì sau xác nhận ở FR-AI-004:
- AI **chỉ dựng khung**: tiêu đề 1–7, các mục 5.1–5.8, 7.1–7.3, bước "Kết thúc quy trình" với 3 nội dung chuẩn.
- Nội dung chuyên môn để trống. Mọi phần mang nhãn "Chưa có căn cứ".

Hộp thoại AI hiện thêm dòng nhắc tập QTKT của chương dịch vụ, lấy theo danh mục ở mục 4. Ví dụ:

> Chương 3 Hô hấp có: QĐ 3375/QĐ-BYT – Tập 1.1; QĐ 3376 – Tập 2.1; QĐ 1035 – Tập 2.2. Chưa nạp vào thư viện.

Phương án thay thế, không khuyến nghị: giữ như hiện nay, AI tự soạn toàn bộ và gắn nhãn "Chưa có căn cứ".

### 4. Danh mục tập QTKT của Bộ (REF-12; sửa REF-05)

- Thêm REF-12: Danh mục 120 QĐ hướng dẫn QTKT còn hiệu lực, tại `docs/data/qtkt-byt-danh-muc.csv`.
- Cột `chuong_qd2538` dùng cho hai việc:
  - Dòng nhắc ở mục 3.
  - Màn hình thư viện lọc văn bản QTKT theo chương.
- Danh mục chỉ là dữ liệu tham chiếu đi kèm app, không tạo sẵn bản ghi văn bản. Tệp PDF vẫn do Document Controller tải lên (FR-LIB-001, giả định A-01).

### 5. Ánh xạ quy trình của Bộ ↔ dịch vụ (FR-SVC-005; ghi chú thêm)

- Khớp theo tên đã chuẩn hóa: bỏ dấu câu, không phân biệt hoa thường.
- Ưu tiên cùng chương với tập. Tên trong tập dài hơn tên danh mục (vd "… dưới hướng dẫn của siêu âm") vẫn được đề xuất, với độ tin cậy thấp hơn.
- Luôn cần Document Controller xác nhận (FR-SVC-006, giữ nguyên).
- Một dịch vụ được ánh xạ tới nhiều quy trình của Bộ. Ví dụ 3.55 "Chọc rửa màng phổi" ứng với cả bản thường và bản dưới hướng dẫn siêu âm. Người soạn chọn quy trình nào làm gốc ở bước 1 của hộp thoại AI. Hộp thoại đã có chọn nguồn.

### 6. Màn hình và bản in đánh số như văn bản của Bộ (FR-PROC-014)

Bản in, xem trước và trang quy trình hiển thị:
- `1. ĐẠI CƯƠNG` … `7. THEO DÕI VÀ XỬ TRÍ TAI BIẾN`, `TÀI LIỆU THAM KHẢO`.
- Phần 6 có tên "TIẾN HÀNH QUY TRÌNH KỸ THUẬT". Bước in theo thứ tự `6.1. Bước 1: <tên bước>` rồi đến mô tả.
- Giai đoạn (FR-PROC-003) vẫn lưu và dùng cho định mức, nhưng không còn là tiêu đề nhóm trên bản in.

## Thay đổi yêu cầu

| Mã | Loại | Nội dung |
|---|---|---|
| FR-LIB-003 | Sửa ghi chú | Thêm luật tách ở mục 1 (đầu quy trình, bỏ mục lục, phần 1–7 nằm trong quy trình). Câu yêu cầu giữ nguyên. |
| FR-LIB-014 | Mới, Must | Khi tách văn bản hướng dẫn QTKT, hệ thống phải lưu văn bản thuần của từng phần (1–7, tài liệu tham khảo) cho mỗi quy trình và liệt kê phần không tìm thấy. |
| FR-AI-019 | Mới, Must | Khi soạn dự thảo từ mục QTKT đã ánh xạ, hệ thống phải điền mỗi phần của bản nháp bằng nguyên văn phần tương ứng của mục nguồn, trừ chỗ yêu cầu của người soạn nói khác (FR-AI-003). |
| FR-AI-020 | Mới, Must | Nếu một phần hoặc bước mang nhãn "Theo hướng dẫn" khác nguyên văn phần nguồn sau chuẩn hóa, thì hệ thống phải đổi nhãn thành "Khác biệt" chưa có lý do và ghi nhật ký. |
| FR-AI-021 | Mới, Should | Nếu không có mục QTKT nào, thì sau xác nhận ở FR-AI-004 hệ thống phải chỉ dựng khung theo văn bản của Bộ và nhắc các tập QTKT của chương theo REF-12. (TBD-22 đã chốt 18/12/2026: chỉ dựng khung.) |
| FR-PROC-014 | Mới, Should | Màn hình và bản in quy trình phải đánh số phần 1–7 và bước 6.n như văn bản hướng dẫn QTKT của Bộ. |
| REF-05 | Sửa | Trỏ tới REF-12. |
| REF-12 | Mới | Danh mục 120 QĐ HD QTKT (Sở Y tế TP.HCM, 12/11/2026), `docs/data/qtkt-byt-danh-muc.csv`. |
| TBD-21 | Mới | Có nạp danh mục kỹ thuật TT 23/2024 để khớp tên với các tập loạt mới hay không. Tạm thời khớp theo tên với QĐ 2538 rồi xác nhận tay. |
| TBD-22 | Mới, đã chốt 18/12/2026 | Chỉ dựng khung khi không có văn bản của Bộ; thí điểm chương 1 Thần kinh (QĐ 2480–2483). |
| FR-LIB-014 | Bổ sung 18/12/2026 | Văn bản theo đề cương QTKT xét nghiệm (vd HD QTKT Vi sinh): mỗi quy trình lưu các phần `overview, preparation, safety, steps, errors, quality, references` (Đại cương, Chuẩn bị, An toàn, Các bước tiến hành, Những sai sót và xử trí, Tiêu chuẩn đánh giá và đảm bảo chất lượng, Tài liệu tham khảo). Tên quy trình viết thường hoặc thiếu dấu chấm sau số vẫn nhận khi có `1. ĐẠI CƯƠNG` ngay sau. |
| FR-AI-019 | Bổ sung 18/12/2026 | Nội dung điền là chữ thuần (không thẻ HTML); dòng bị ngắt giữa câu do PDF được nối lại, chỉ đổi khoảng trắng. Mẫu xét nghiệm: An toàn vào ô Thận trọng, Sai sót và xử trí kèm nguyên văn phần 6 Tiêu chuẩn chất lượng vào ô Theo dõi; mỗi mục `4.n` là một bước. |
| FR-PROC-014 | Bổ sung 18/12/2026 | Quy trình mang mẫu "Xét nghiệm" (trường `qtkt_layout`) hiện và in theo đề cương xét nghiệm: 1. Đại cương, 2. Chuẩn bị, 3. An toàn, 4. Các bước tiến hành (bước `4.n`), 5. Những sai sót và xử trí, Tài liệu tham khảo. |
| REF-13 | Mới | 8 tập HD QTKT nạp sẵn (QĐ 3375, 3376, 2531, 2532, 3073, 3074, 2633, 2643/QĐ-BYT), PDF ở `normcore/procedure/data/qtkt/` (Git LFS), bảng kê `manifest.json`. |

**Cách ghi:** `srs.md`, `use-cases.md`, `implementation-plan.md`, `test-cases.md` là tài liệu chỉ đọc (CI chặn PR sửa). Các dòng ở bảng này và ở "Ca kiểm thử mới" có hiệu lực như bản sửa của các tài liệu đó; truy vết: FR-LIB-014 → UC-001, FEAT-020; FR-AI-019..021 → UC-004, FEAT-024; FR-PROC-014 → UC-006, FEAT-007.

## Ca kiểm thử mới

| Mã | Nội dung |
|---|---|
| TC-LIB-09 | Tách tập Hô hấp 1.1 cho ra 97 mục. Mục 7 có tên "CHỌC RỬA MÀNG PHỔI DƯỚI HƯỚNG DẪN CỦA SIÊU ÂM" và đủ 8 phần. Phần chuẩn bị chứa "5.8. Kiểm tra hồ sơ và người bệnh". |
| TC-LIB-10 | Dòng mục lục có dấu chấm dẫn và số trang không tạo mục. Dòng chữ ký số ở chân trang không có trong `plain_text`. |
| TC-AI-12 | Với mục nguồn là quy trình 7 và yêu cầu không nói khác: phần Chỉ định của bản nháp trùng nguyên văn "Tràn mủ màng phổi, ổ cặn màng phổi. Tràn máu màng phổi cũ.". Mọi phần mang "Theo hướng dẫn". |
| TC-AI-13 | AI (giả lập) trả phần Chống chỉ định đã viết lại mà vẫn gắn "Theo hướng dẫn": hệ thống đổi thành "Khác biệt" chưa có lý do; gửi duyệt bị từ chối theo FR-PROC-008 tới khi có lý do. |
| TC-AI-14 | Yêu cầu "kim luồn 14G": bước 4 mang "Khác biệt", `request_excerpt` chứa "14G". Các bước khác mang "Theo hướng dẫn". |
| TC-AI-15 | Dịch vụ không có mục nguồn: bản nháp chỉ có khung 1–7, 5.1–5.8. Hộp thoại nhắc các tập QTKT của chương. (Theo TBD-22.) |
| TC-PROC-10 | Bản in quy trình có tiêu đề "6. TIẾN HÀNH QUY TRÌNH KỸ THUẬT" và bước "6.1. Bước 1: …" theo thứ tự bước. |
| TC-LIB-11 | Đề cương xét nghiệm: quy trình "1. Vi khuẩn nhuộm soi" (tên viết thường) có 7 phần mẫu xét nghiệm; tên "178 PHẪU THUẬT …" thiếu dấu chấm vẫn là quy trình 178. (`test_mau_xet_nghiem_ten_viet_thuong_va_6_phan`, `test_ten_quy_trinh_thieu_dau_cham_sau_so`) |
| TC-AI-16 | Mục nguồn mẫu xét nghiệm: ô Thận trọng = phần An toàn; ô Theo dõi = Sai sót + "6. TIÊU CHUẨN ĐÁNH GIÁ VÀ ĐẢM BẢO CHẤT LƯỢNG" + phần Tiêu chuẩn; bước theo `4.n`; không lệch nguyên văn. (`test_mau_xet_nghiem_dien_vao_o_va_tach_buoc_4n`) |
| TC-PROC-11 | Quy trình mẫu "Xét nghiệm" in các phần 1. ĐẠI CƯƠNG … 5. NHỮNG SAI SÓT VÀ XỬ TRÍ, bước "4.1. Bước 1: …". (`test_mau_xet_nghiem_in_theo_de_cuong_xet_nghiem`) |
| TC-LIB-12 | Bảng kê 8 tập có tệp, số QĐ khớp REF-12; lệnh nạp nhận ra tệp con trỏ Git LFS. (`test_import_qtkt.py`) |

Mẫu văn bản thật dùng cho test được cắt ngắn: 2–3 quy trình của tập Hô hấp 1.1, lưu ở `normcore/tests/fixtures/qtkt/`. Không đưa nguyên tập vào repo.

## Tệp sẽ sửa

**Tài liệu:**
- Phiếu này (thay cho sửa `docs/srs.md`, `use-cases.md`, `implementation-plan.md`, `test-cases.md`, là tài liệu chỉ đọc).
- `docs/data-model.md`: NC Legal Section thêm `procedure_parts`, `missing_parts`; NC Clinical Procedure thêm `qtkt_layout`.
- `docs/rtm.md` và `docs/verification-report.md`: sinh lại.

**Mã:**

| Tệp | Thay đổi |
|---|---|
| `normcore/library/sections.py` | Luật tách mới, hàm thuần |
| `normcore/nc_library/doctype/nc_legal_section/nc_legal_section.json` | Hai trường mới |
| `normcore/ai/prompts_install.py` | `DRAFT_PROCEDURE-v3` |
| `normcore/procedure/ai_draft.py` | Gửi nguồn theo phần, kiểm FR-AI-020, dựng khung FR-AI-021 |
| `normcore/api/procedure.py` | Dòng nhắc tập QTKT |
| `normcore/public/js/ai_draft_dialog.js` | Hiện dòng nhắc |
| `normcore/procedure/printing.py`, `normcore/api/procedure_workflow.py` (dựng bản in) | FR-PROC-014 |
| `normcore/procedure/data/qtkt_byt_danh_muc.csv` | Bản sao REF-12 |

**Test:** unit cho bộ tách và phép so nguyên văn, cùng FrappeTestCase cho luồng soạn với nhà cung cấp AI giả lập.

## Ảnh hưởng

- Nhập văn bản không phải QTKT (luật, thông tư, tách theo "Điều") không đổi.
- Quy trình đã soạn không bị sửa. Bản nháp mới mới theo v3.
- Số token mỗi lần soạn tăng, vì nguồn gửi đủ nội dung quy trình. Quy trình 7 Hô hấp khoảng 2.500 chữ. Hạn mức tháng (FR-AI-013) giữ nguyên.
- ~~Không đưa toàn văn các tập của Bộ vào repo.~~ Chủ dự án quyết định 18/12/2026: đưa 8 tập vào repo qua Git LFS để triển khai không phải tải lên lại; nạp bằng `bench --site <site> execute normcore.library.import_qtkt.run` (bỏ qua tập đã có). Máy chủ phải cài git-lfs. Hai tập Tạo hình là bản rà soát (Repaired), cần thay bằng bản chính thức.
- CI (test site) và deploy staging đặt `GIT_LFS_SKIP_SMUDGE=1`: hai luồng này clone hoặc fetch từ bản checkout không có đối tượng LFS, nếu tải PDF sẽ hỏng ("remote missing object"). Trên staging, muốn nạp thư viện QTKT thì `git lfs pull` trong `apps/normcore` (remote GitHub) trước.
- Văn bản có hiệu lực từ 01/01/2028 (các tập 2) được nạp nhưng chưa được tự chọn làm nguồn cho tới ngày hiệu lực.
