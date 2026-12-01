# Giả định của NORM-103 (thời điểm xóa cờ "Cần cập nhật")

Tệp theo quy ước ASM-NORM32-02. Quyết định của BA khi thiết kế (CLAUDE.md mục 2, mục 6; "câu hỏi của chính BA khi thiết kế: tự quyết"), theo yêu cầu của Lead trên NORM-103 (bình luận `01a23097-942f-7a0f-806f-2901708c7b40`).

| Mã | TBD | FEAT/BR | Lựa chọn | Chỗ trong mã | Trạng thái |
| :-- | :-- | :-- | :-- | :-- | :-- |
| ASM-NORM103-01 | — | FR-WF-011, FR-NORM-015, DI-03, ASM-013-06 | Cờ `needs_update` của bộ cũ không gỡ khi `new_version` tạo bộ mới (bộ cũ vẫn đang hiệu lực); gỡ về 0 khi bộ mới được khóa, đúng lúc `lock_norm_set` chuyển bộ cũ sang "Đã thay thế". `step_change_note` giữ làm lịch sử. Căn cứ: FR-WF-011 "đang dựa trên", `architecture.md` (vòng lặp khép lại khi bộ mới được khóa), `_flag_norm_sets` không gắn cờ bộ "Đã thay thế". Làm rõ ASM-013-06: phần "không gỡ cờ ở bộ nguồn" chỉ đúng tại thời điểm tạo phiên bản. | `nc_norm_set.py::lock_norm_set` | Quyết định BA |
| ASM-NORM103-02 | — | FR-WF-011 | Bộ nguồn ở "Nháp"/"Đã xác nhận chuyên môn" không bị thay thế khi khóa bộ khác → giữ cờ. Dữ liệu cũ: bộ "Đã thay thế" đang có `needs_update` = 1 gỡ bằng patch một lần, idempotent. | `patches/clear_replaced_needs_update.py` | Quyết định BA |
| ASM-NORM103-03 | — | NFR-CMP-001, CF-005, DEF-NORM94-01 | Test mới chạy trong `ci.yml` hiện có (`run-tests --app normcore`). Đổi CI sang Frappe v16 / self-hosted runner là sửa `.github/` (chỉ đọc với agent) → việc của người theo DEF-NORM94-01; NORM-103 không chặn vì việc đó. Dev ghi phiên bản Frappe đã chạy test vào implementation-log. | `.github/workflows/ci.yml` (không đổi) | Quyết định BA |
