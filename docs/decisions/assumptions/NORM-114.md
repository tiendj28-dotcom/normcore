# Giả định của NORM-114 (giao diện Normcore theo vai trò, bề mặt `/nc`)

Quyết định của BA khi thiết kế (CLAUDE.md mục 2, mục 6; "câu hỏi của chính BA khi thiết kế: tự quyết"). Sửa thiết kế: AMD-NORM114-01.

| Mã | TBD | FEAT/BR | Lựa chọn | Chỗ trong mã | Trạng thái |
| :-- | :-- | :-- | :-- | :-- | :-- |
| ASM-NORM114-01 | — | NORM-114, ADR-010 | "Site mới hoàn toàn" hiểu là **bề mặt mới trong cùng site**, đường dẫn `/nc`, không phải site Frappe thứ hai: site thứ hai cần CSDL riêng, đồng bộ dữ liệu và trái ADR-016 (mỗi bệnh viện một site). Đơn giản nhất, đảo ngược được (xóa thư mục), cùng phiên đăng nhập và cùng quyền. | `normcore/www/nc.py`, `nc.html` | Quyết định BA |
| ASM-NORM114-02 | — | FR-ACC-001..008, data-model mục 4 | 12 vai của bản mẫu là **cách trình bày** trên 10 vai trò NC sẵn có, không phải vai trò mới. Ánh xạ ở `technical-design.md` mục 2.3. "Điều dưỡng trưởng", "Bác sĩ soạn", "Kỹ thuật viên trưởng" cùng dựa trên NC Clinician (KTV trưởng, ĐD trưởng mở thêm khi người có NC Department Head); quyền thật vẫn do server và phạm vi khoa quyết. | `normcore/api/nc_portal.py::PERSONAS` | Quyết định BA |
| ASM-NORM114-03 | — | NFR-USE-001 | Trang chọn vai chỉ hiện vai người dùng **đang giữ**; người giữ một vai vào thẳng màn hình đầu của vai đó. Administrator và System Manager thấy cả 12 vai (để kiểm thử, dựng demo). Bản đồ nghiệp vụ (đối chiếu 41 SCR-DSK) ai cũng xem được, ô của màn hình không mở được thì xám, ghi "Không có quyền". | `nc_portal.get_boot`, `NcRolePicker.vue`, `NcBusinessMap.vue` | Quyết định BA |
| ASM-NORM114-04 | — | NORM-114 | Không viết API nghiệp vụ mới trong NORM-114. Hành động bản mẫu có mà chưa có API (ví dụ sửa ma trận quyền, sửa mẫu định mức, sửa trường lẻ của danh mục) dùng `frappe.client.save`/`set_value` khi DocType cho phép và controller tự kiểm `validate`; còn lại hiện nút "Mở trên Desk". Danh sách từng màn hình ở `ui-design.md` mục 4 cột "Đường ghi". | `nc_app/api.js` | Quyết định BA |
| ASM-NORM114-05 | — | NFR-MNT-003, CLAUDE.md mục 4 | Chuỗi giao diện viết gốc tiếng Anh, bọc `__()`, bản dịch ở `normcore/translations/vi.d/NORM-114.csv` như các trang Vue hiện có. Trang `/nc` không có `frappe.boot` của Desk, nên `nc.py` đưa từ điển dịch của ngôn ngữ người dùng vào `window.nc_boot.messages`; `__()` của ứng dụng tra từ điển này, thiếu thì trả chuỗi gốc. | `nc.py`, `nc_app/i18n.js` | Quyết định BA |
| ASM-NORM114-06 | — | design.md mục 1, AMD-NORM114-01 | Màu, phông, bo góc lấy nguyên từ bản mẫu (Brand Guideline Medcons) và chỉ áp trong `/nc`. Phông Be Vietnam Pro dùng lại tệp sẵn có ở `normcore/public/fonts/be-vietnam-pro/` (AMD-UX12-01), không nhúng base64 như bản mẫu. | `nc_app/nc_app.bundle.css` | Quyết định BA |
| ASM-NORM114-07 | — | NORM-114 | Số liệu mẫu trong bản mẫu (Bệnh viện Minh An, giá 405.000 đ…) **không** đưa vào app; mọi con số trên `/nc` lấy từ API. Bản mẫu chỉ là chuẩn bố cục, câu chữ và luồng thao tác. | — | Quyết định BA |
| ASM-NORM114-08 | — | NORM-114 | Làm cả 61 màn hình trong một issue, chia task theo nhóm vai (mỗi task một commit, một PR), vì mô tả issue yêu cầu một giao diện trọn vẹn và mọi màn hình chỉ là lớp trình bày trên API có sẵn. Nếu Lead muốn giao từng phần, các task T04–T12 tách được thành issue con mà không đổi thiết kế. | `tasks.md` | Quyết định BA |
| ASM-NORM114-09 | — | NFR-USE-004 | Kích thước kiểm chính 1366 × 768 (máy bàn) và 1024 × 768 dọc/ngang (máy tính bảng, riêng "Phiếu bấm giờ" theo bản mẫu lớp `.tab`, nút ≥ 48px). Dưới 640px dùng luật thu gọn của bản mẫu; không cam kết điện thoại. | `nc_app.bundle.css` | Quyết định BA |

## ASM-NORM114-10 — Hàm thuần vai ở `core/nc_personas.py`
TD 2.2 đặt `PERSONAS`, `personas_for` trong `api/nc_portal.py`. `frappe` không import được trong môi trường pytest thuần (CLAUDE.md mục 4), nên hàm thuần nằm ở `normcore/core/nc_personas.py`, `nc_portal` xuất lại. Danh sách tệp được phép của test canh (T13) thêm tệp này. Không đổi hành vi.

## ASM-NORM114-11 — Chuỗi giao diện viết tiếng Việt trong mã
TD 2.5/UI mục 5 nói chuỗi gốc tiếng Anh qua `__()`. Bản mẫu đã là tiếng Việt và NFR-USE-001 yêu cầu nhãn tiếng Việt, nên mã giữ chuỗi tiếng Việt gốc, `__()` cho phép ghi đè bằng `vi.d/NORM-114.csv`. Chờ Lead xác nhận nếu muốn đổi sang khóa tiếng Anh.

## ASM-NORM114-12 — Test canh phạm vi diff chỉ kiểm khi có `origin/develop`
TD/T13 (a) so `git diff` với gốc nhánh và nói "không dùng skip". Job "Test trên site Frappe" của CI cài app từ bản clone cục bộ, không có remote `develop` (`git fetch` thoát 128) và không sửa được `.github/`. Test thử lấy `origin/develop`; không lấy được thì bỏ qua riêng bước (a) trong job đó. Bước (a) vẫn chạy thật ở job "Tài liệu, golden, unit test" (`fetch-depth: 0`) và trên máy dev. Các kiểm (b), (c), (d) luôn chạy. Chờ Lead xác nhận.
