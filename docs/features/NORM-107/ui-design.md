# NORM-107 — Thiết kế giao diện

Một màn hình: **SCR-DSK-026 Bàn so sánh giá** (`normcore/public/js/price_compare/PriceCompare.vue`). **Không đổi template, CSS hay chuỗi dịch**; chỉ sửa khối `<script>` (technical-design mục 3). Không thêm tệp dịch.

## 1. Trạng thái sau sửa

| Vùng | Trước (lỗi) | Sau |
| :-- | :-- | :-- |
| Hộp `div.alert.alert-warning role="alert"` (dòng 11) | Luôn hiện "Không mở được Bàn so sánh giá." khi mở có `run` | Chỉ hiện khi `get_comparison` lỗi thật (thông báo máy chủ, hoặc chuỗi cũ) |
| Khối kịch bản `section.nc-pc__scenario` | `aria-busy="true"` kẹt mãi | `aria-busy="true"` khi đang tải kịch bản, về `"false"` khi xong (cả thành công lẫn lỗi) |
| Dòng "Kịch bản đang mở {0} · {1} thay đổi · tính lúc {2}" | Hiện | Hiện như cũ khi có kịch bản mở (ví dụ TG-2026-019) |
| Nút "Xem kịch bản" | Chạy | Chạy như cũ (bật/tắt `showScenario`, `aria-pressed`) |
| Nút "Kịch bản mới" / liên kết "Tạo kịch bản" | Hộp msgprint đỏ, panel không mở | Hỏi xác nhận → tạo → tải lại kịch bản → mở panel kịch bản |
| Panel chi tiết khi tải lại (đổi bộ lọc, đổi CPI) | Mất dòng đang chọn | Giữ dòng đang chọn nếu còn trong bảng |
| Mở không tham số `run` | (không lỗi) | Như cũ: chọn lần tính giá |

## 2. Trợ năng

Giữ nguyên: hộp lỗi `role="alert"` chỉ xuất hiện khi có lỗi thật, nên trình đọc màn hình không còn đọc cảnh báo giả mỗi lần mở trang. `aria-busy` của khối kịch bản phản ánh đúng trạng thái tải.

## 3. Kiểm trên trình duyệt (QA, staging)

1. `/app/price-compare?run=TG-2026-018`: không hộp vàng; console (F12) không lỗi.
2. `/app/price-compare`: không hộp vàng; console không lỗi.
3. "Xem kịch bản" bật/tắt panel; "Kịch bản mới" tạo và mở panel kịch bản.
4. Mở lần tính có kịch bản TG-2026-019 đang mở: dòng "Kịch bản đang mở TG-2026-019 · …" hiện.
5. Đính ảnh chụp mỗi bước vào acceptance.
