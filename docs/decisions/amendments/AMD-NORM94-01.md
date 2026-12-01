# AMD-NORM94-01 — NC Auditor được in và xuất tệp (H-07)

Mã theo quy tắc tránh conflict (tiền tố issue). Quyết định BA khi thiết kế NORM-94, theo quyết định của chủ dự án ngày 01/12/2026 ghi trong biên bản yêu cầu sửa lỗi đính kèm NORM-94 (mục 2.2 và 4, H-07).

- **Vấn đề**: ASM-132 (FEAT-039) hiểu "R = đọc" của cột Auditor (`data-model.md` mục 4) là chỉ cờ `read`, không `print`, `export`, `report`. Nghiệm thu đợt 4: Kiểm soát xuất danh sách bị 403, không in được. Chủ dự án quyết: Kiểm soát cần quyền in và xuất tệp.
- **Căn cứ không mâu thuẫn tài liệu bậc cao**: FR-ACC-007 (`srs.md`) cấm NC Auditor tạo, sửa, xóa, duyệt; in và xuất là thao tác đọc. FR-AUD-004 đòi ghi nhật ký mỗi lần xuất tệp tài chính (đã có `core/audit.log_export`). TC-CLS-44 chỉ kiểm không có quyền ghi.
- **Phương án**: cột Auditor "R" = `read` + `print` + `export` + `report` ở permlevel 0 trên mọi DocType nghiệp vụ có NC Auditor đọc. Giữ 0 cho mọi cờ ghi (`core/readonly.WRITE_PTYPES`), giữ NC-06 của `scripts/check_conventions.py`.
- **Tệp sửa**: `docs/data-model.md` mục 4 (câu chú thích cột Auditor, đã sửa trong thiết kế NORM-94); DocType JSON có dòng quyền NC Auditor; `scripts/conventions/perm_matrix/` nếu ma trận khai cờ chi tiết.
- **Thay thế**: ASM-132 (phần "không `report`, `export`, `print`").
- **Ảnh hưởng FEAT khác**: FEAT-001 (TC-ACC-04), FEAT-039 (TC-CLS-44) — test so cờ quyền có thể phải cập nhật danh sách cờ của NC Auditor; xem ASM-NORM94-08. Không ảnh hưởng số liệu tiền.
