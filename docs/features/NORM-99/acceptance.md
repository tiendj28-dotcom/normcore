# Nghiệm thu NORM-99: đặt ngôn ngữ hệ thống tiếng Việt (H-04)

Người nghiệm thu: QA (Multica). Commit đã kiểm: `93e69a489b4ca10d0d85d4ea28c1ff7612ac64d9` (PR #105).

| Tiêu chí (TD mục 3) | Bằng chứng | Kết quả |
| :-- | :-- | :-- |
| 1-2 Patch đặt vi, chạy lại giữ app_name | `test_NORM99_patch_dat_vi`, `test_NORM99_patch_chay_lai_giu_app_name` nằm trong bộ bench, xanh | Đạt |
| 3 Khai báo hook/patch | `test_hook_registry.py::TestNorm99` (2 test), pytest 1361 passed | Đạt |
| 4-5 Khách en → vi; tự chọn và người đăng nhập được giữ | `test_site_locale.py` trong bộ bench | Đạt |
| 6 Trang /login, #forgot không còn nhãn tiếng Anh | `test_NORM99_trang_dang_nhap_khong_con_nhan_tieng_anh` | Đạt |
| 7 Email đặt lại mật khẩu tiếng Việt | `test_NORM99_email_dat_lai_mat_khau_tieng_viet` | Đạt |
| 8-9 Bản dịch v16 và chuỗi JS đủ | `test_norm99_login_vi.py`, `test_NORM99_chuoi_js_dang_nhap_co_ban_dich` | Đạt |
| 10 Toàn bộ test xanh, site sạch | `bench new-site normcore-verify.test` + `run-tests --app normcore`: Ran 2377 tests, OK, rc=0; site đã xóa | Đạt |
| pytest unit + golden + độ phủ | 1361 passed, độ phủ costing/benchmark 98% | Đạt |
| check_conventions, build_rtm | check_conventions rc=0; build_rtm không vấn đề mới (Must chưa có TC: 0) | Đạt |
| CI PR | cả 2 job pass ở `93e69a4` | Đạt |
| Soát diff test, phạm vi, tài liệu chỉ đọc | test_hook_registry chỉ thêm lớp mới; không xóa/skip/nới test; không chạm srs/test-cases/use-cases/golden/plan | Đạt |

Giới hạn: chưa kiểm bằng trình duyệt vì staging chưa có bản sửa trước merge và nghiệm thu v16 chỉ làm được sau deploy (As-Built mục "Việc của người vận hành"). Ghi chú nhỏ: chú thích `normcore/core/site_locale.py:27` dẫn ASM-NORM99-03, nên là ASM-NORM99-06 (không chặn, không đổi mã).
