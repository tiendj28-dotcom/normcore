# AMD-UX12-01 — Giao diện tối giản (bản 1.2 của ux-foundations.md và design.md)

Mã theo quy tắc tránh conflict (tiền tố việc). Quyết định của chủ dự án trong yêu cầu "làm lại lớp giao diện Normcore" ngày 15/12/2026.

- **Vấn đề**: `ux-foundations.md` mục A1 và `design.md` mục 1 đặt hướng "giao diện làm việc, mật độ thông tin cao". Rà soát trên site thật cho thấy người dùng bệnh viện công (bác sĩ, trưởng khoa, kỹ thuật viên xét nghiệm, kế toán, lãnh đạo) mở màn hình không biết mình đang ở bước nào của chuỗi Quy trình → Định mức → Giá thành → Giá duyệt và việc tiếp theo là gì: đầu trang có 5 đến 9 nút ngang hàng, lưới định mức 16 cột, trang chủ 33 lối tắt, nhiều mã kỹ thuật thay cho tên. Chi tiết: `docs/ux-1.2/ra-soat-giao-dien.md`.
- **Phương án**: thay "mật độ thông tin cao" bằng "tối giản, một việc chính mỗi màn hình" với 8 nguyên tắc (ux-foundations.md mục A6). Giữ nguyên mã SCR-DSK-xxx và 5 nguyên tắc mục A5. Chỉ sửa lớp giao diện: không đổi DocType, công thức tính giá, phân quyền, workflow, API.
- **Quyết định đi kèm** (chủ dự án giao "tự quyết"):
  1. Phông: Be Vietnam Pro cho toàn bộ Desk của site (tệp phông đặt trong app, không tải từ ngoài); cột số dùng `tabular-nums` thay cho phông đơn cách. Hệ quả: các app khác cùng site cũng đổi phông.
  2. Trang chủ: lối tắt danh mục và cấu hình thu vào khối "Danh mục và thiết lập", mặc định đóng (ẩn bớt, không bỏ).
  3. Form Bộ định mức (bước đệm của SCR-DSK-013) vẫn còn, nhưng mọi lối đi từ Dịch vụ, thanh chuỗi, Lần tính giá mở thẳng lưới định mức.
  4. Thanh bên hợp nhất cho các phân hệ Normcore: chưa làm ở bản 1.2 (UXQ-07).
- **Tệp sửa (tài liệu)**: `docs/ux-foundations.md` (bản 1.2), `docs/design.md` (bản 1.2), `docs/ux-1.2/ra-soat-giao-dien.md` (mới).
- **Tệp sửa (mã, chỉ lớp giao diện)**: `normcore/public/css/normcore.css`, `normcore/public/fonts/be-vietnam-pro/`, `normcore/public/js/nc_chain_bar.js`, `nc_ui.js`, `nc_form_actions.js` (mới); `normcore/hook_registry/UX-12.json`, `normcore/hooks.py` (nạp CSS); `normcore/fixtures/custom_html_block.json` (khối "NC Trang chủ"); ba trang Vue (`norm_grid`, `procedure_editor`, `price_compare`); tệp `.js` của form Dịch vụ kỹ thuật, Lần tính giá, Giá thành dịch vụ, Phương án giá, Hệ thống xét nghiệm, trang Nhập Excel; `normcore/translations/vi.d/UX-12.csv`, hai dòng ở `36-feat-036.csv` và `00-base.csv`.
- **Quyền**: không đổi. Thanh chuỗi và khối "Việc tiếp theo" chỉ đọc dữ liệu qua API và quyền đọc sẵn có; bước người dùng không có quyền đọc hiện "Không có quyền xem".
- **Ảnh hưởng FEAT khác**: mọi FEAT có màn hình thuộc 4 luồng (FEAT-009, 012, 015, 024, 025, 031, 032, 033, 036, 038 và các FEAT liên quan). Không ảnh hưởng số liệu tiền, golden, TC nghiệp vụ.
- **Kiểm thử bị ảnh hưởng**: ba test canh giữ so `normcore/public/js/norm_grid/` và `normcore/api/norm.py` với `origin/develop` (`test_feat_025_ui::test_luoi_va_api_norm_giu_nguyen`, `test_feat_038_ui::test_luoi_va_api_norm_khong_doi`, `test_time_study_ui::test_luoi_va_api_norm_khong_doi`) báo lỗi chừng nào nhánh này chưa gộp vào `develop`, vì SCR-DSK-014 nằm trong phạm vi làm lại. `normcore/api/norm.py` không đổi. Test không bị sửa.
