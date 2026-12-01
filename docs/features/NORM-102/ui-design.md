# NORM-102 — Thiết kế giao diện

## SCR-DSK-028 Hộp thoại Xuất hồ sơ (`normcore/public/js/export_dialog.js`)

Loại hiện thực: hộp thoại Desk (`frappe.ui.Dialog`) của FEAT-019 — **không đổi mã giao diện**. Lỗi nằm ở máy chủ: `get_export_options` trả `bundle = null` (TD mục 1). Sau bản sửa, máy chủ trả đúng hình dạng cũ `{file_url, creation}` nên hộp thoại tự hiện link.

Hành vi cần kiểm (bằng tay, sau T02):

| Tình huống | Hiển thị ở khối "Whole file set" (bản dịch: "Toàn bộ hồ sơ") |
| :-- | :-- |
| Lần tính đã khóa, chưa đóng gói | Không có dòng "Tệp nén gần nhất" (`bundle = null`) |
| Đã đóng gói (kể cả khi tên tệp có hậu tố hash) | Link "Tệp nén gần nhất (<thời điểm tạo>)" trỏ tới `file_url` của bản ghi File mới nhất |
| Bấm "Đóng gói" lại, nhận realtime `done` | Banner xanh "Đã đóng gói hồ sơ. Tải tệp nén" với `file_url` mới; mở lại hộp thoại thì "Tệp nén gần nhất" trỏ cùng `file_url` đó và thời điểm mới |
| Đóng gói lỗi | Banner đỏ như cũ; mở lại hộp thoại vẫn thấy link bản cũ |
| Người dùng chỉ đọc dịch vụ (Trưởng khoa), lần tính chưa khóa | Không có link (như cũ) |

API: `normcore.api.export.get_export_options` (mở hộp thoại), `normcore.api.export.export_bundle` (nút "Đóng gói") — tham số và kết quả không đổi.

Chuỗi giao diện: không thêm chuỗi mới; "Latest archive" đã có bản dịch ở `normcore/translations/vi.d/FEAT-019.csv`. 1366 × 768, bàn phím, tương phản: không đổi so với FEAT-019.

Không có task giao diện thêm trong `tasks.md`.
