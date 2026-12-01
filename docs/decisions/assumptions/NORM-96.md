# Giả định của NORM-96 (kiểm luồng xác nhận khoa của phương án giá)

Tệp theo quy ước ASM-NORM32-02. Quyết định của BA khi thiết kế (CLAUDE.md mục 2, mục 6; "câu hỏi của chính BA khi thiết kế: tự quyết").

| Mã | TBD | FEAT/BR | Lựa chọn | Chỗ trong mã | Trạng thái |
| :-- | :-- | :-- | :-- | :-- | :-- |
| ASM-NORM96-01 | — | FR-ACC-002, data-model mục 4 | "KTV" trong mô tả issue không phải vai trò riêng: ma trận 10 vai trò không có vai trò KTV; KTV dùng NC Clinician như bác sĩ. Test dùng một người dùng NC Clinician gán khoa Xét nghiệm. | `api/test_price_proposal.py` | Quyết định BA |
| ASM-NORM96-02 | — | TC-PRICE-04 | TC-PRICE-04 mô tả 2 khoa; NORM-96 kiểm thêm 3 khoa (mô phỏng PAG-2026-107) bằng lớp test mới mang cùng mã TC. Không đổi test 2 khoa cũ. | `TestNORM96DeptConfirmation` | Quyết định BA |
| ASM-NORM96-03 | — | FR-ACC-003, YC-02 | Người dùng test có User Permission NC Department `apply_to_all_doctypes = 1` (như tạo tay trên Desk ở site nghiệm thu), không chỉ `permissions.assign_department`. | `_grant_all` | Quyết định BA |
| ASM-NORM96-04 | — | NORM-96 tiêu chí 4 | "Ma trận quyền đợt 4" = chạy lại các test quyền hiện có (TC-ACC-01..04, TC-CLS-44, scope child, `check_conventions.py`) + một test động mới cho NC Norm Set, NC Clinical Procedure; không viết lại bộ quét. | `tests/test_feat_039.py`, `tests/unit/test_permission_matrix.py` | Quyết định BA |
| ASM-NORM96-05 | — | NORM-96 việc cần làm 1 | Đăng nhập tay tk.ngoai/tk.xn/tk.cdha trên site nghiệm thu là việc của người vận hành (agent không vào được site, NORM-94 mục 1.2); bằng chứng của agent là test `frappe.set_user`. Kịch bản kiểm tay ghi ở technical-design mục 5 và As-Built. | — | Quyết định BA |
