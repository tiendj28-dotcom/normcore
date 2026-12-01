# Giả định của NORM-105 (YC-07 + H-07, kiểm phần chưa test được)

Quyết định của BA khi thiết kế (CLAUDE.md mục 2, mục 6).

| Mã | TBD | FEAT/BR | Lựa chọn | Chỗ trong mã | Trạng thái |
| :-- | :-- | :-- | :-- | :-- | :-- |
| ASM-NORM105-01 | — | FR-PRICE-003, YC-07, ASM-NORM94-04 | "Hộp thoại vẫn dùng chính API này" thỏa khi hộp thoại gọi `apply_action` với `acknowledged` (bí danh của `acknowledged_rows`, cùng `_ack_names`, cùng `approve_errors`). Không đổi JS sang `acknowledged_rows` vì `test_feat_030_ui.py:71` khóa chuỗi cũ. | `nc_price_proposal.js` (không đổi) | Quyết định BA |
| ASM-NORM105-02 | — | FR-ACC-007, TC-CLS-44, H-07 | Biên bản nêu "19 lệnh nghiệp vụ ghi" nhưng không có danh sách trong repo. Test dùng danh sách tường minh 20 lệnh (15 lệnh TC-CLS-44 đã có + 5 lệnh luồng duyệt), kiểm `len == 20` — bao trọn và chặt hơn con số của biên bản. | `tests/test_norm94_h07.py` | Quyết định BA |
| ASM-NORM105-03 | — | FR-ACC-002, AMD-NORM94-01, H-07 | "Quyền nằm trong fixtures" hiểu là quyền khai ở DocType JSON của app (áp bằng `bench migrate`), không dùng Custom DocPerm; site có Custom DocPerm cũ của NC Auditor thì reset về mặc định (runbook bước 6). | DocType JSON (không đổi) | Quyết định BA |
| ASM-NORM105-04 | — | FR-AUD-004, H-07 | Sự kiện "Xuất tệp" bắt buộc cho các lệnh xuất của app (hộp thoại Xuất hồ sơ, In PDF/DOCX quy trình). Export danh sách của Desk (`export_query`) là chức năng lõi Frappe, không ghi NC Audit Event; không thêm hook trong NORM-105. | `api/export.py::_send`, `procedure_workflow.download_*` (không đổi) | Quyết định BA |
