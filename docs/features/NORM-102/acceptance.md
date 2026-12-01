# Nghiệm thu NORM-102: get_export_options trả bundle = null sau khi tạo lại hồ sơ nén

Người nghiệm thu: QA (Multica). Commit đã kiểm: `803fd3cfa1660aa200594d9187ccf9e3bd57f172` (PR #101).

| Tiêu chí | Bằng chứng | Kết quả |
| :-- | :-- | :-- |
| Hộp thoại lấy tệp nén mới nhất theo bản ghi File gắn lần tính, không theo tên | diff `normcore/api/export.py`: `_bundle_records` (attached_to + LIKE đã thoát ký tự đại diện, `creation desc`), `get_export_options` dùng `[0]`; test `test_NORM102_options_lay_ban_moi_nhat` | Đạt |
| Tạo lại khi trùng tên trên đĩa vẫn thấy bản mới | `test_NORM102_tao_lai_khi_trung_ten_tren_dia` | Đạt |
| Chỉ còn một tệp mỗi lần tính; lỗi đóng gói giữ bản cũ | `test_NORM102_chi_con_mot_tep_moi_lan_tinh`, `test_NORM102_loi_giu_ban_cu` (chèn trước, xóa sau) | Đạt |
| Không dùng tệp của lần tính khác | `test_NORM102_khong_dung_tep_khac` | Đạt |
| Dữ liệu cũ được dọn | patch `norm102_dedupe_bundles` (idempotent) + test patch | Đạt |
| Site sạch, toàn bộ test | `bench new-site normcore-verify.test` + `run-tests --app normcore`: Ran 2309 tests in 867s, OK; site đã xóa | Đạt |
| Pytest unit + golden + độ phủ | 1324 passed, độ phủ 98%; golden_engine/golden_cls rc=0; `build_rtm.py docs` không vấn đề mới; `check_conventions.py` rc=0 | Đạt |
| Soát diff test | `git diff origin/develop...HEAD -- normcore/api/test_export.py` không có dòng `-`; chỉ thêm test, giữ nguyên assertion cũ; không skip | Đạt |
| Phạm vi, tài liệu chỉ đọc | 4 tệp mã (export.py, test_export.py, patch, patches.txt) + hồ sơ; không chạm docs chỉ đọc | Đạt |
| CI PR #101 | "Test trên site Frappe v15" và "Tài liệu, golden, unit test" đều pass | Đạt |

Giới hạn: chưa kiểm bằng trình duyệt trên http://112.213.88.40:8100 vì staging chưa chứa bản sửa (chưa merge); hành vi hộp thoại kiểm qua API `get_export_options` trong test, quyền xuất theo vai trò qua `test_quyen_xuat_theo_vai_tro`. Điểm phụ không chặn: `if n1 != recs[0].name:` bọc assertion trong `test_NORM102_chi_con_mot_tep_moi_lan_tinh`.
