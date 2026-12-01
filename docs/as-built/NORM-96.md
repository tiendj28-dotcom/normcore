# As-Built NORM-96 — Kiểm luồng xác nhận khoa của phương án giá bằng tài khoản trưởng khoa

Issue NORM-96. Thiết kế: `docs/features/NORM-96/technical-design.md`; nhật ký: `docs/features/NORM-96/implementation-log.md`; giả định: `docs/decisions/assumptions/NORM-96.md`.
Mã sản phẩm: **không đổi** (hành vi đã đúng theo FEAT-030 và NORM-94 YC-02). Chỉ thêm test `frappe.set_user` trong `normcore/api/test_price_proposal.py` (lớp `TestNORM96DeptConfirmation`); `_grant_all` chuyển từ `TestYC02UserPermission` lên `ActionCase` để dùng chung (test cũ không đổi).
Giới hạn: agent không đăng nhập tay trên site nghiệm thu (ASM-NORM96-05); bằng chứng là test tự động, kịch bản kiểm tay ở mục cuối.

## Tiêu chí ↔ test

| # | Tiêu chí | Test |
| :-: | :-- | :-- |
| 1 | Mỗi trưởng khoa (tk.ngoai, tk.xn, tk.cdha) xác nhận khoa mình, ghi `confirmed_by`, `confirmed_on`, `note` | `test_TC_PRICE_04_ba_truong_khoa_xac_nhan_khoa_minh` |
| 2 | Sau người thứ ba sang "Chờ phê duyệt"; Giám đốc nhận đúng một thông báo, không sớm hơn; thông báo của trưởng khoa được đánh dấu đã đọc | cùng test |
| 3 | Xác nhận khoa khác (có/không `department`, kể cả khoa không có dòng) bị `PermissionError`, CSDL, Version, Notification Log không đổi; không xác nhận lại hay ghi đè | `test_TC_PRICE_04_tu_choi_xac_nhan_khoa_khac`, `test_TC_PRICE_04_khong_xac_nhan_lai_hay_ghi_de` |
| 4 | Bác sĩ/KTV (NC Clinician) không mở được phiếu | `test_NORM96_vai_tro_khac_khong_xac_nhan` |
| 5 | Kiểm soát chỉ đọc (mọi hành động và `save` bị từ chối) | cùng test |
| 6 | Tài chính đọc/ghi như cũ, không xác nhận; Giám đốc không xác nhận | cùng test |
| 7 | Danh sách phiếu của trưởng khoa đúng theo khoa | `test_NORM96_danh_sach_theo_khoa` |
| 8 | Phạm vi khoa ở NC Norm Set, NC Clinical Procedure không bị nới | `test_TC_CLS_44_pham_vi_khoa_doctype_khac_khong_noi` |
| 9 | Ma trận quyền đợt 4 xanh (TC-ACC-01..04, TC-CLS-44, scope child, `check_conventions`) | `test_permission_matrix.py`, `tests.test_feat_039`, `tests.test_feat_001`, `core.test_scope_child` |
| 10 | Toàn bộ test, golden, RTM xanh | xem implementation-log, PR |

## Kịch bản kiểm tay (người vận hành, site nghiệm thu)

Phiếu PAG-2026-107 ở "Chờ khoa xác nhận".
1. tk.ngoai mở `/app/nc-price-proposal/PAG-2026-107` (v16: `/desk/...`), bấm "Xác nhận" cho khoa Ngoại: dòng Ngoại "Đã xác nhận" kèm người, thời điểm; trạng thái vẫn "Chờ khoa xác nhận".
2. Console: `frappe.call("normcore.api.price_proposal.apply_action", {proposal: "PAG-2026-107", action: "Xác nhận", department: "<mã khoa XN>"})` → lỗi "Bạn không phải trưởng khoa của khoa … hoặc khoa này đã xác nhận".
3. Lặp với tk.xn (thử khoa CĐHA) và tk.cdha (thử khoa Ngoại). Sau tk.cdha: "Chờ phê duyệt", Giám đốc có thông báo.
4. bs.ngoai và KTV: "Không đủ quyền", danh sách không có phiếu. Kiểm soát: chỉ đọc. Tài chính: đọc/ghi như trước.
5. Permission Inspector cho NC Norm Set, NC Clinical Procedure, NC Equipment với tk.ngoai: chỉ khoa Ngoại.
