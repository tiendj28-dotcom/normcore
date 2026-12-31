# FEAT-040 — Nhật ký thực hiện

| Task | Việc đã làm | Kiểm |
| :-- | :-- | :-- |
| T01 | Module thuần và test golden | `pytest normcore/tests/golden` đạt |
| T02 | Bộ mức, phân loại đơn vị, ba patch | `bench migrate` trên tám site thử thoát 0; TC-ALW-01 đến 06, 09, 26 đạt |
| T03 | Loại hưởng phụ cấp, dòng theo ca | TC-ALW-10 đạt |
| T04 | Số kế toán, tính giá, đối soát | TC-ALW-12 đến 18, 20 đến 22 đạt |
| T05 | Giải trình, Phụ lục II, III | TC-ALW-23, 24 đạt |
| T06 | Màn hình | `bench build` đạt; đã bấm thử trên trình duyệt |
| T07 | Hồi quy | Xem `docs/as-built/FEAT-040.md` mục 6 |

Lỗi do test tìm ra và đã sửa: lần tính của đơn vị chưa khai nhóm bị "Tính lỗi"; tính lại ghi trùng sự kiện chuyển trạng thái; dòng theo ca thiếu `resource_doctype`, `basis`; bảng kế toán hiện hai cột trống; màn định mức lỗi khi dữ liệu không có nhóm dòng.
