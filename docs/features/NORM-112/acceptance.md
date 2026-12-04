# Nghiệm thu NORM-112 — YC-07 (xác nhận dưới giá thành qua API) và YC-03 (create_revision)

Kiểm trên staging http://112.213.88.40:8100 ngày 2026-12-04, không sửa mã. Dữ liệu thử tiền tố `NT6-` do Administrator tạo; giám đốc thử `nt6.director@normcore.local` (role NC Director, tạo mới vì không có mật khẩu của giamdoc@anbinh.demo — cùng role, cùng đường mã).

| Bước | Thao tác | Kết quả | Đạt |
| :-- | :-- | :-- | :-- |
| 1 | `create_proposal` từ TG-2026-009 (Đã khóa), hạ giá đề xuất GV-DV-TEST-A = 250.000 < giá thành 287.745,46 (`below_cost=1`), Gửi duyệt → Xác nhận khoa | PAG-2026-111/112/113/114 ở "Chờ phê duyệt" | Đạt |
| 2 | NC Director gọi `apply_action(PAG-2026-111, "Phê duyệt", acknowledged_rows=[])` | Lỗi "Dòng GV-DV-TEST-A … giá đề xuất 250.000 thấp hơn giá thành toàn bộ 287.745,46, Giám đốc cần xác nhận riêng dòng này"; phiếu vẫn "Chờ phê duyệt", `director_ack` 0 | Đạt |
| 3a | `acknowledged_rows=[<tên dòng>]` (PAG-2026-111) | "Đã duyệt"; `director_ack=1` đúng dòng GV-DV-TEST-A, dòng B = 0; sinh lịch sử giá (250.000, 2027-01-01, PAG-2026-111) | Đạt |
| 3b | `acknowledged_rows=["GV-DV-TEST-A"]` (mã dịch vụ) trên PAG-2026-113 (apply_from 2027-02-01) | "Đã duyệt"; `director_ack` A=1, B=0; lịch sử giá 250.000 ngày 2027-02-01 | Đạt |
| 3c | Cùng gọi trên PAG-2026-112 (apply_from trùng 2027-01-01) | Bị chặn "Trùng lịch sử giá" (ASM-030-09), phiếu giữ "Chờ phê duyệt" — hành vi thiết kế, không phải lỗi | Đạt |
| 4 | Giao diện (Playwright, giám đốc thử) PAG-2026-114: nút Phê duyệt → hộp thoại có hộp kiểm theo dòng; bấm duyệt khi chưa tích | Không duyệt, phiếu giữ "Chờ phê duyệt", `director_ack` 0 | Đạt |
| 4 | Tích hộp kiểm dòng GV-DV-TEST-A rồi Phê duyệt | "Đã duyệt", `director_ack` A=1, B=0 | Đạt |
| 5 | `create_revision(QT-GV-DV-TEST-B-GV-K01-v1)` (Đã ban hành, không có nháp) | Tạo QT-…-v2 "Nháp", `existing=0`; gọi lại trả v2 `existing=1`; sửa `overview` của v2 được; PUT lên v1 bị từ chối "Quy trình đã ban hành, không sửa được"; v1 giữ nguyên | Đạt |
| 5 | Vai trò không quyền: NC Clinician, NC Auditor, NC Director gọi `create_revision` | `PermissionError` "Bạn không có quyền sửa đổi quy trình này" | Đạt |

Ảnh chụp (đính kèm bình luận): `nt6-dialog.png`, `nt6-chua-tich.png`, `nt6-da-duyet.png`.

Ghi chú: bước 5 dùng quy trình dữ liệu vàng `QT-GV-DV-TEST-B-GV-K01` (không có quy trình `NT6-` nào ở "Đã ban hành"; tạo mới cần cả chu trình duyệt) và gọi bằng Administrator; bản nháp v2 (nội dung "NT6- sửa nội dung") và PAG-2026-110…114, user `nt6.director@normcore.local` còn trên staging để dọn.

Phạm vi: không chạy bộ test bench, không có PR/diff — đây là kiểm đầu-cuối trên staging.
