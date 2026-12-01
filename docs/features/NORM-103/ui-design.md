# NORM-103 — Thiết kế giao diện

Không có màn hình mới, không đổi mã giao diện (`nc_norm_set.js`, `nc_norm_set_list.js` giữ nguyên).

Hệ quả hiển thị của thay đổi dữ liệu (TD mục 2), dùng để QA kiểm tay trên SCR-DSK-013 (Danh sách bộ định mức) và form NC Norm Set:

| Thời điểm | Bộ cũ (v1) | Bộ mới (v2) |
| :-- | :-- | :-- |
| Ban hành quy trình mới | "Đã khóa", nhãn phụ vàng "Cần cập nhật"; form có dải vàng "Cần cập nhật: …" | — |
| Sau "Tạo phiên bản theo quy trình mới" | Không đổi (vẫn nhãn và dải vàng) | "Nháp", không nhãn "Cần cập nhật" |
| Sau khi NC Finance khóa v2 | "Đã thay thế", **không còn** nhãn phụ và dải vàng; không xuất hiện khi lọc "Cần cập nhật" = Có | "Đã khóa" |

Không có nhãn mới nên không thêm bản dịch.
