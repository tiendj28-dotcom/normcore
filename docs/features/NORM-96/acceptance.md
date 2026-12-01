# NORM-96 — Nghiệm thu (QA Multica, Tester iu)

Commit đã kiểm: `18c552debc3d1adb4eb523aca2bce6e27973076b` (PR #106). Chỉ thêm hồ sơ, không đổi mã/test.

| Tiêu chí | Bằng chứng | Kết quả |
| :-- | :-- | :-- |
| 3 trưởng khoa xác nhận khoa mình, ghi người + thời điểm | `test_TC_PRICE_04_ba_truong_khoa_xac_nhan_khoa_minh` | Đạt |
| Sau người thứ ba sang "Chờ phê duyệt", Giám đốc nhận thông báo | cùng test | Đạt |
| Xác nhận khoa khác, xác nhận lại, ghi đè bị từ chối | `test_TC_PRICE_04_tu_choi_xac_nhan_khoa_khac`, `..._khong_xac_nhan_lai_hay_ghi_de` | Đạt |
| Bác sĩ/KTV bị chặn; Kiểm soát chỉ đọc; Tài chính như cũ | `test_NORM96_vai_tro_khac_khong_xac_nhan` | Đạt |
| Danh sách theo khoa | `test_NORM96_danh_sach_theo_khoa` | Đạt |
| Phạm vi khoa DocType khác không nới | `test_TC_CLS_44_pham_vi_khoa_doctype_khac_khong_noi` + ma trận quyền cũ | Đạt |
| Toàn bộ test trên site sạch `normcore-verify.test` | `bench run-tests --app normcore`: Ran 2282 tests, OK (805s); site đã drop | Đạt |
| golden_engine.py, golden_cls.py, check_conventions.py | chạy, không lỗi | Đạt |
| Diff test | không xóa/skip/nới; 12 dòng bị xóa là `_grant_all` chuyển lên `ActionCase` (TD mục 2) | Đạt |
| Phạm vi, tài liệu chỉ đọc | mã sản phẩm không đổi; không chạm tài liệu chỉ đọc | Đạt |
| CI PR #106 | 2 job pass | Đạt |

## Giới hạn
- Máy QA không có pytest; unit và độ phủ dựa vào CI xanh và Reviewer (1318 passed, phủ 98%).
- Chưa kiểm bằng trình duyệt với tk.ngoai/tk.xn/tk.cdha: không có mật khẩu tài khoản test (ASM-NORM96-05). Bằng chứng là test `frappe.set_user`.
- Ghi chú không chặn: test `test_TC_CLS_44_...` mang mã TC-CLS-44 nhưng kiểm phạm vi khoa (FR-ACC-003), nên Test ref của TC-CLS-44 có thể gán nhầm; BA nên đổi tên về sau.
