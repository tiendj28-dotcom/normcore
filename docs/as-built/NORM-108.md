# As-Built NORM-108 — CI chạy Frappe v16 và cập nhật tài liệu nền tảng (H-02, YC-01)

Issue NORM-108. NFR-CMP-001, ADR-001, DEF-NORM94-01, CF-005. Căn cứ: chủ dự án quyết 01/12/2026 chấp nhận Frappe v16, không cài lại v15; ủy quyền sửa `.github/` và `docs/srs.md` cho riêng NORM-108 ghi ở bình luận của người dùng trên issue ("1", trả lời câu hỏi của Dev). Không đổi DocType, quyền, công thức, golden.

## Đã đổi
- `.github/workflows/ci.yml`: job `site-tests` dùng `bench init --frappe-branch version-16`, chạy trên `[self-hosted, normcore-staging]` (runner `normcore-vps`), Python 3.14, Node 24; bench đặt trong `$RUNNER_TEMP`; cổng MariaDB/Redis dời sang 13306/13100/11100 để không đụng bench dev; log in `FRAPPE_VERSION` và dừng nếu không phải `16.`. Job `docs-and-unit` giữ nguyên (ubuntu-22.04).
- Bước "Tài liệu chỉ đọc không bị đổi trong PR" bỏ qua khi PR có nhãn `doc-change-approved` (cần để PR này sửa được `docs/srs.md`); PR khác vẫn bị kiểm như cũ.
- `docs/srs.md`: NFR-CMP-001, C-01 và các câu "Frappe v15" thành v16, ghi ngày 01/12/2026.
- `docs/architecture.md`: C-01, ADR-001 (thêm ghi chú sửa 04/12/2026), các câu "v15".
- `docs/rtm.md`, `docs/verification-report.md`: do `build_rtm.py docs` sinh lại.

## Rà mã v16
- `normcore/tests/unit/test_query_fields_v16.py` (đã có từ NORM-94) quét AST toàn bộ mã app: hàm SQL dạng chuỗi trong `fields`/`fieldname`/`pluck`, `order_by`, `group_by`, khóa `filters`. Chạy: 7 passed, không còn vi phạm.
- Test YC-01 (`api/test_norm_version.py`, `api/test_norm103_versioning.py`) **chưa chạy được trên v16 tại bench dev** (bench dev là 15.127.1). Kết quả v16 sẽ có ở job CI của PR này.

## App có chạy được không cần ERPNext?
- Mã: không có `import erpnext`/`hrms` trong `normcore/` (chỉ một dòng chú thích ở `api/procedure_workflow.py:566`); `hooks.py` `required_apps = []`.
- CI: bench chỉ có frappe + normcore (`list-apps` được in ra log).
- Hook `erpnext...company_restriction.has_inherited_permission` chỉ xuất hiện trên site có ERPNext (site nghiệm thu). Chưa kiểm được ảnh hưởng của nó lên quyền NC vì bench dev không có ERPNext/v16; không chặn trong `hooks.py` khi chưa có bằng chứng sai kết quả. Việc còn lại: người vận hành chạy `Permission Inspector` trên site nghiệm thu sau merge; nếu sai, mở issue riêng.

## Chưa làm / lệch
- `CLAUDE.md` mục 1 và 4 còn ghi v15 (DEF-NORM94-01), ngoài phạm vi được ủy quyền.
- Bench dev, preview, staging vẫn cần người vận hành đồng bộ phiên bản.
- Job `site-tests` mới chưa chạy trước khi mở PR: cần xác nhận Docker dùng được trên runner, Python 3.14/Node 24 đúng yêu cầu v16.
