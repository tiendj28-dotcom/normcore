# Danh mục Hướng dẫn quy trình kỹ thuật (QTKT) do Bộ Y tế ban hành

Tệp dữ liệu: `qtkt-byt-danh-muc.csv` (122 quyết định: 120 từ nguồn chính, thêm 1585 và 1920/QĐ-BYT ngày 25/12/2026). Ngày của 375, 623, 782 đã sửa theo văn bản gốc hoặc vì nguồn ghi đảo ngày/tháng (AMD-QTKT-02).

**Nguồn chính:** Sở Y tế TP.HCM, bài "Cập nhật Quy trình kỹ thuật chuyên ngành do Bộ Y tế ban hành (đến tháng 11 năm 2026)", cập nhật 12/11/2026. Danh mục gồm các QĐ còn hiệu lực và các QĐ có hiệu lực từ 01/01/2028.
https://medinet.hochiminhcity.gov.vn/chuyen-muc/cap-nhat-quy-trinh-ky-thuat-chuyen-nganh-do-bo-y-te-ban-hanh-den-thang-11-nam-2-cmobile4524-76505.aspx

**Nguồn đối chiếu:**
- kcb.vn, mục Tài liệu › Quy trình kỹ thuật: chỉ đăng 6 bài (Tạo hình – Thẩm mỹ, Tâm thần, Vi sinh 1 và 2, Hô hấp 1.1 và 2.1).
- kcb.vn/quy-trinh: 12 QĐ cũ, 2016–2020.
- luatvietnam.vn, thuvienphapluat.vn.

## Các cột của tệp CSV

| Cột | Nội dung |
|---|---|
| `chuong_qd2538` | Chương tương ứng trong QĐ 2538 / TT 23/2024 (1–30). Để trống khi không thuộc chương nào: truyền nhiễm, ghép tạng, phẫu thuật nội soi đa chuyên khoa. |
| `nhom_syt` | Tên nhóm chuyên khoa theo bài của Sở Y tế. |
| `hieu_luc_tu` | Chỉ ghi khi văn bản nêu rõ ngày hiệu lực (01/01/2028). |
| `loat` | `moi`: loạt "Tài liệu chuyên môn … Tập x" ban hành 2025–2026, bám theo chương của TT 23/2024. Đây là khung chuẩn để AI soạn. |
| | `cu`: các QĐ 2008–2022, phần lớn sẽ bị loạt mới thay thế. |
| | `le`: các QTKT lẻ cho một kỹ thuật. |

## Độ phủ của loạt mới theo chương QĐ 2538

- **25/30 chương đã có loạt mới.**
- **5 chương chưa có loạt mới:**

| Chương | Tên chương | QĐ cũ còn dùng |
|---|---|---|
| 4 | Tiêu hóa | 3805/2014 và các QĐ ngoại tiêu hóa 2014–2017 |
| 12 | Sinh dục nam | 196/2014 (PT tiết niệu – nam học) |
| 15 | Da và lớp bao phủ | Da liễu 4790/2017, Bỏng 635/2013 |
| 21 | Gây mê hồi sức | 782/2016, 1904/2014 |
| 22 | Kỹ thuật chung | không có |

## Điểm còn ngờ

- **Răng Hàm Mặt** (3634, 3635) đang được xếp tạm vào chương 11 "Mũi họng miệng". Chưa đối chiếu với mục lục của tập.
- **Sản phụ khoa** (1296, 1396) được xếp vào chương 13. Nội dung có thể phủ cả chương 14 "Sản khoa – Sơ sinh".
- **Ngày ban hành lệch giữa các nguồn.** Có thể Sở Y tế đã đảo ngày và tháng. Cần xem bản ký để chốt.

| QĐ | Sở Y tế | Nguồn khác |
|---|---|---|
| 1296/QĐ-BYT | 05/08/2026 | 08/05/2026 |
| 916/QĐ-BYT | 04/08/2026 | 08/04/2026 |
| 3073/QĐ-BYT | 10/02/2026 | 02/10/2026 |
