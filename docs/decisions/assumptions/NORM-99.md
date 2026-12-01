# Giả định của NORM-99 (đặt ngôn ngữ hệ thống tiếng Việt, H-04)

Tệp theo quy ước ASM-NORM32-02. Quyết định của BA khi thiết kế (CLAUDE.md mục 2, mục 6; "câu hỏi của chính BA khi thiết kế: tự quyết").

| Mã | TBD | FEAT/BR | Lựa chọn | Chỗ trong mã | Trạng thái |
| :-- | :-- | :-- | :-- | :-- | :-- |
| ASM-NORM99-01 | — | NFR-USE-001, H-04 | Ngôn ngữ mặc định `vi` nay đặt bằng mã: patch `set_system_language_vi` (chạy một lần mỗi site) và `after_install`. Thay phần "không sửa mã" của ASM-NORM86-01 và phần H-04 của ASM-NORM94-10 (H-05 vẫn là cấu hình site). Căn cứ: mô tả issue NORM-99 do chủ dự án tạo ("Đặt `language = vi` qua patch"). Đảo ngược được: đổi System Settings; migrate sau không ghi đè. | `normcore/core/site_locale.py`, `normcore/patches/set_system_language_vi.py` | Quyết định BA |
| ASM-NORM99-02 | — | NFR-USE-001 | Khách chưa tự chọn ngôn ngữ (không `_lang`, không cookie `preferred_language`) dùng ngôn ngữ hệ thống, **không** theo `Accept-Language` của trình duyệt (Frappe mặc định ưu tiên `Accept-Language` hơn System Settings, `frappe/translate.py::get_language`). Khách tự chọn vẫn được giữ. Phương án đơn giản, cấu hình được qua System Settings. | `site_locale.guest_language` (`before_request`) | Quyết định BA |
| ASM-NORM99-03 | — | NFR-USE-001 | Khi cả `Website Settings.app_name` và `System Settings.app_name` trống, đặt `System Settings.app_name = "Normcore"` (tránh tiêu đề "Đăng nhập vào sinh tố" do `vi.po` dịch "Frappe"). Có giá trị thì giữ. | `site_locale.ensure_site_language` | Quyết định BA |
| ASM-NORM99-04 | — | H-04 | Không đổi `User.language` của người dùng hiện có (người đã chọn `en` có chủ ý). Tiêu chí issue chỉ nói khách. Người vận hành đổi nếu cần (lệnh ở As-Built). | — | Quyết định BA |
| ASM-NORM99-05 | — | NFR-USE-001, DEF-NORM94-01 | Bản dịch bổ sung chỉ cho chuỗi Frappe v16 chưa có trong `frappe/locale/vi.po` nhánh `version-16` (đối chiếu 01/12/2026, 35 chuỗi); để ở `vi.d/NORM-99.csv`, không sửa app `frappe`. Chuỗi đã có bản dịch của Frappe không dịch lại. | `normcore/translations/vi.d/NORM-99.csv` | Quyết định BA |
